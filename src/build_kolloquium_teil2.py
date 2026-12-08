"""Kolloquium-Praesentation Teil 2 (Gruppe 4) erstellen, mit Sprechernotizen.

Aufbau, Farben, Schrift und Hintergrundbilder wie bei den Folien von Teil 1
(src/build_folien_paket_a.py, src/build_design.py). 15 Minuten, drei Sprecher zu je ca. 5 Minuten.
Inhalte: docs/entscheidungsprotokoll.md (E-01 bis E-16), docs/konzept.md, docs/lifecycle.md,
docs/rueckmeldung.md, docs/ergebnisse/h1_wiederholung.csv, h2h3_gruppentests.csv, h2h3_regression.csv.

    python src/build_kolloquium_teil2.py

Optional: pip install python-pptx
Quellen (APA 7):
Canny, S. (2025). python-pptx documentation. https://python-pptx.readthedocs.io/
"""
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt

from build_folien_paket_a import GREEN, GREY, LIGHT, NAMEN, NAVY, WHITE, card, out_dir, text

QUELLEN = 'Quellen: SBB AG (o. J.), Reis & Housley (2022), MeteoSchweiz (2026)'
SPRECHER = {'A': 'Aladin', 'T': 'Timon', 'E': 'Enis'}
DESIGN = out_dir() / 'design'


def base(prs, number, who, title, notes, seconds, title_slide=False):
    """Leere Folie mit Hintergrundbild, Titel, Fusszeile und Sprechernotiz."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    image = 'hintergrund_titel.png' if title_slide else 'hintergrund_inhalt.png'
    s.shapes.add_picture(str(DESIGN / image), 0, 0, prs.slide_width, prs.slide_height)
    if not title_slide:
        text(s, .5, .35, 12.3, .6, title, 30, NAVY, True, space=6)
        text(s, .5, 7.08, 11.9, .3, f'Gruppe 4 · {SPRECHER[who]} | {QUELLEN}', 10, GREY)
        # Nummer aus der Position in der Praesentation, damit eingefuegte Folien nicht stoeren
        text(s, 12.4, 7.06, .5, .3, str(len(prs.slides)), 11, GREY)
    # Redezeit aus der Wortzahl der Notiz (rund 130 Woerter pro Minute), auf 5 Sekunden gerundet
    seconds = round(len(notes.split()) / 130 * 60 / 5) * 5 if seconds else 0
    zeit = f'Ca. {seconds} Sekunden. ' if seconds else 'Anhang. '
    s.notes_slide.notes_text_frame.text = f'{zeit}Sprecher: {SPRECHER[who]}. {notes}'
    return s


def lead(s, value, y=1.3, h=.7):
    """Leitsatz unter dem Titel (gruen, fett)."""
    text(s, .55, y, 12.2, h, value, 20, GREEN, True)


def panel(s, x, y, w, h, head, body, size=14, tag=None):
    """Hellblaue Karte mit gruener Ueberschrift und Text; optional Marke unten."""
    card(s, x, y, w, h, fill=LIGHT, line=None)
    text(s, x + .25, y + .15, w - .5, .44, head, 17, GREEN, True)
    text(s, x + .25, y + .65, w - .5, h - .8, body, size, NAVY, space=6)
    if tag:
        text(s, x + .25, y + h - .45, w - .5, .35, tag, 12, GREEN, True)


def table(s, x, y, widths, rows, size=12, row_h=.5, head_size=13):
    """Tabelle mit gruener Kopfzeile und abwechselnden Zeilen."""
    shape = s.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y), Inches(sum(widths)),
                               Inches(row_h * len(rows)))
    t = shape.table
    for i, w in enumerate(widths):
        t.columns[i].width = Inches(w)
    for r, row in enumerate(rows):
        t.rows[r].height = Inches(row_h)
        for c, value in enumerate(row):
            cell = t.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(.08)
            cell.margin_top = cell.margin_bottom = Inches(.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor.from_string(GREEN if r == 0 else (LIGHT if r % 2 else WHITE))
            frame = cell.text_frame
            frame.word_wrap = True
            p = frame.paragraphs[0]
            p.text = value
            p.font.name = 'Aptos'
            p.font.size = Pt(head_size if r == 0 else size)
            p.font.bold = (r == 0) or (c == 0)
            p.font.color.rgb = RGBColor.from_string(WHITE if r == 0 else NAVY)
    return shape


def main():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    prs.core_properties.title = 'ÖV und Wetter: Kolloquium Teil 2'
    prs.core_properties.author = 'Gruppe 4'
    prs.core_properties.subject = 'Prognose des Verspätungsrisikos: Lifecycle, Entscheide, Hypothesen, Ausblick'

    # ---------------- Aladin (Folien 1 bis 7) ----------------
    # 1 Titel
    s = base(prs, 1, 'A', None,
             'Begrüssung. Wir stellen Teil 2 unserer Projektarbeit vor. In Teil 1 haben wir untersucht, '
             'wie stark das Wetter die Pünktlichkeit beeinflusst. In Teil 2 ist daraus eine Prognose für '
             'Pendlerinnen und Pendler geworden. Ich beginne mit dem Anwendungsfall, dem Dashboard und dem Speicher, '
             'danach zeigt Timon den Lifecycle, die Daten und die wichtigsten Probleme, und Enis erklärt '
             'Forschungsfrage, Hypothesen, Ergebnisse und den Ausblick.', 30, title_slide=True)
    text(s, .55, 1.3, 9.3, .5, 'PROJEKTARBEIT TEIL 2 · KOLLOQUIUM', 18, GREEN, True)
    text(s, .55, 1.85, 9.3, 1.9, 'Lässt sich die Verspätung im öV vorhersagen?', 40, NAVY, True, space=0)
    text(s, .55, 3.75, 9.3, .6, 'Prognose für Pendlerinnen und Pendler', 24, GREEN, True)
    text(s, .55, 4.5, 9.3, .5, f'Gruppe 4: {NAMEN}', 20)

    # 2 Ablauf
    s = base(prs, 2, 'A', 'Ablauf: drei Teile zu je fünf Minuten',
             'Kurz zum Ablauf: Ich zeige Rückmeldung, Anwendungsfall, Prognose, Dashboard und Speicher. '
             'Timon zeigt den Lifecycle mit Daten und Problemen, Enis Forschungsfrage, Hypothesen, '
             'Ergebnisse und was bis zur finalen Abgabe noch fehlt.', 30)
    lead(s, 'Vom Wetter-Effekt in Teil 1 zur Prognose in Teil 2')
    panel(s, .55, 2.2, 3.95, 3.9, 'Aladin · 5 Min.',
          '• Rückmeldung zu Teil 1\n• Anwendungsfall und Aktualität\n• Serving: Prognose mit zwei Modellen\n• Dashboard heute\n• Speicher und Technologie', 17)
    panel(s, 4.7, 2.2, 3.95, 3.9, 'Timon · 5 Min.',
          '• Lifecycle in Teil 2\n• Daten und Bereinigung\n• Probleme und Entscheide\n• Wetter und Zielvariable', 17)
    panel(s, 8.85, 2.2, 3.95, 3.9, 'Enis · 5 Min.',
          '• Forschungsfrage\n• Hypothesen: was blieb, was neu ist\n• Ergebnisse H1 bis H3\n• Finales Ziel und offene Punkte', 17)
    text(s, .55, 6.3, 12.2, .5, 'Danach 7 Minuten Diskussion. Alle Entscheide mit Begründung: docs/entscheidungsprotokoll.md (E-01 bis E-16).', 14, GREY)

    # 3 Rueckmeldung
    s = base(prs, 3, 'A', 'Rückmeldung zu Teil 1 und unsere Antwort',
             'Aus dem Kolloquium 1 haben wir drei Rückmeldungen der Dozentin mitgenommen. Erstens sollen wir '
             'uns auf eine Zielgruppe festlegen, zum Beispiel Pendler. Zweitens entsteht der Nutzen nur mit '
             'Prognosen, und dazu gehört ein Konzept, was es für den Live-Betrieb braucht. Drittens wurde '
             'gefragt, warum wir DuckDB, Stream und CSV nutzen, und Parquet wurde genannt. Dazu kamen drei '
             'Fragen: Wer ist die Zielgruppe und wie aktuell müssen die Daten sein, welche Entscheide im '
             'Lifecycle prüfen unsere Hypothesen, und welche Kriterien geben bei der Speicherwahl den '
             'Ausschlag. Die Antworten zeige ich auf den nächsten Folien: Zielgruppe auf Folie 4, Speicher '
             'auf Folie 7, die Hypothesen erklärt Enis auf Folie 13.', 55)
    table(s, .55, 1.4, [5.3, 6.9], [
        ['Rückmeldung der Dozentin', 'Unsere Antwort'],
        ['Auf eine Zielgruppe festlegen, z. B. Pendler', 'Pendlerinnen und Pendler im Regionalverkehr der Ostschweiz (E-01)'],
        ['Nutzen entsteht mit Livedaten und Predictions', 'Prognose bis 3 Tage voraus, Serving Option B mit zwei Modellen (E-02, E-03)'],
        ['Warum DuckDB, Stream und CSV? Parquet?', 'Speicherwahl nach Kriterien, MongoDB-Vergleich bis Januar (Folie 7)'],
        ['Frage 2 im Kolloquium: Wie vollständig müssen die Daten sein?', 'Neue Hypothese H4: Linie vergleichbar ab 80 % gemessener Ankünfte (Folie 13)'],
    ], size=14, row_h=.8, head_size=15)
    text(s, .55, 5.85, 12.2, .8, 'Die Forschungsfrage aus Teil 1 bleibt als Unterfrage erhalten. Aus der Rückmeldung entsteht eine neue Hauptfrage.', 15, GREY)

    # 4 Anwendungsfall
    s = base(prs, 4, 'A', 'Anwendungsfall und Aktualität',
             'Unsere Zielgruppe sind Pendlerinnen und Pendler im Regionalverkehr der Ostschweiz, also in den '
             'Kantonen Thurgau, St. Gallen und Appenzell, mit Bahn und Bus. Die Entscheidung, die wir '
             'unterstützen wollen, ist ganz konkret: Nehme ich bei der erwarteten Wetterlage auf meiner Linie '
             'einen früheren Kurs, oder plane ich mehr Umsteigezeit ein? Dafür muss die Prognose nicht '
             'sekundengenau sein, es genügt das Risiko pro Linie und Stunde. Die Aktualität richtet sich nach '
             'der Wetterprognose: Sie ist für drei Tage verlässlich genug, weiter voraus wird sie zu '
             'unsicher. Die Wetterprognose rufen wir deshalb täglich ab, die Ist-Daten laden wir täglich für '
             'den Vortag. Ehrlich einordnen müssen wir den Effekt: Der mittlere Wettereffekt in Teil 1 war '
             'klein, rund 13 Sekunden. Darum zeigen wir den Anteil der Halte mit mindestens drei Minuten '
             'Verspätung und nicht den Mittelwert.', 60)
    lead(s, 'Wer nutzt das Ergebnis, und wie aktuell müssen die Daten sein?')
    panel(s, .55, 2.15, 3.95, 3.5, 'Zielgruppe',
          'Pendlerinnen und Pendler im Regionalverkehr der Ostschweiz (TG, SG, AR, AI), Bahn und Bus.', 17)
    panel(s, 4.7, 2.15, 3.95, 3.5, 'Entscheidung',
          '«Nehme ich bei der erwarteten Wetterlage auf meiner Linie einen früheren Kurs, oder plane ich mehr Umsteigezeit ein?»', 17)
    panel(s, 8.85, 2.15, 3.95, 3.5, 'Aktualität',
          'Prognose höchstens 3 Tage voraus. Wetterprognose täglich abrufen, Ist-Daten täglich für den Vortag.', 17)
    text(s, .55, 5.85, 12.2, .9, 'Der mittlere Wettereffekt ist klein (rund +13 Sekunden). Darum zeigen wir den Anteil der Halte mit mindestens 3 Minuten Verspätung. Begründungen: E-01, E-03.', 15, GREY)

    # 5 Serving
    s = base(prs, 5, 'A', 'Serving: Prognose mit Baseline und zwei Modellen',
             'Als Serving haben wir Option B gewählt, Machine Learning. Das Modell sagt voraus, ob ein Halt '
             'mindestens drei Minuten verspätet ist. Wir vergleichen drei Varianten: eine Baseline ohne Wetter, '
             'nämlich die übliche Verspätungsrate pro Linie, Stunde und Wochentag, dann eine logistische '
             'Regression und ein Gradient Boosting. So sehen wir, ob das Wetter die Prognose überhaupt '
             'verbessert. Die Güte messen wir mit ROC-AUC, PR-AUC, Brier-Score und Kalibrierung. Wichtig ist '
             'die Aufteilung der Daten: Wir teilen nach Zeit auf, nicht zufällig. Trainiert wird von Juli '
             '2025 bis Februar 2026, validiert im März 2026 und getestet im Oktober und November 2026. Bei '
             'einer zufälligen Aufteilung würde das Modell Nachbarn der Testdaten im Training sehen, '
             'das Ergebnis wäre zu gut. Die Prognose gilt pro Linie, Stunde und Wochentag. Das Dashboard '
             'zeigt sie an.', 70)
    panel(s, .55, 1.4, 6.0, 4.4, 'Modelle und Auswertung',
          '• Ziel: Halt mindestens 3 Minuten verspätet (ja/nein)\n• Baseline: Verspätungsrate pro Linie, Stunde, Wochentag, ohne Wetter\n'
          '• Modell 1: logistische Regression\n• Modell 2: Gradient Boosting\n• Metriken: ROC-AUC, PR-AUC, Brier-Score, Kalibrierung\n'
          '• Prognoseebene: Slot = Linie × Stunde × Wochentag', 16)
    panel(s, 6.75, 1.4, 6.0, 4.4, 'Aufteilung nach Zeit',
          '• Training: Juli 2025 bis Februar 2026\n• Validierung: März 2026\n• Test: Oktober und November 2026\n'
          '• Keine zufällige Aufteilung: Halte derselben Fahrt sind ähnlich, das Ergebnis wäre durch ein Datenleck zu gut\n'
          '• Anzeige: Prognose pro Linie im Dashboard', 16)
    text(s, .55, 6.0, 12.2, .8, 'Warum Option B: Der Nutzen entsteht laut Rückmeldung durch Predictions. Begründungen: E-02, E-05, E-08, E-09, E-10.', 15, GREY)

    # 6 Dashboard heute: Auslieferung, die schon laeuft (Teil-2-Arbeit Paket B)
    s = base(prs, 6, 'A', 'Auslieferung heute: das Dashboard',
             'Die Prognose braucht einen Ort, an dem die Pendlerin sie sieht. Dieses Dashboard läuft schon '
             'heute. Man gibt eine Linie ein und sieht, wie oft sie bei normalem Wetter, bei starkem '
             'Niederschlag und bei Schnee oder Frost mindestens drei Minuten zu spät ist, dazu die Reserve, '
             'die in neun von zehn Fällen reicht. Ein Hinweis zeigt, ob genug Ankünfte gemessen sind, das ist '
             'unsere Hypothese H4. Die Daten kommen als vorberechnetes Aggregat aus der Analysetabelle, '
             'das Dashboard ist eine statische Seite ohne Server. Bis Januar kommt die Prognose pro Linie '
             'dazu.', 45)
    s.shapes.add_picture(str(DESIGN / 'dashboard_meine_linie.png'), Inches(.55), Inches(1.4), Inches(7.6))
    panel(s, 8.4, 1.4, 4.35, 4.3, 'Was es heute zeigt',
          '• Ansicht «Meine Linie»: Anteil ≥ 3 Min. verspätet nach Wetterlage, Reserve für 9 von 10 Halten\n'
          '• Hinweis, ob genug Ankünfte gemessen sind (H4, ≥ 80 %)\n'
          '• Weitere Ansichten: Bahn und Bus (H1 bis H3), Datenqualität, Data Lifecycle\n'
          '• Bis Januar: Prognose pro Linie', 14)
    text(s, .55, 6.0, 12.2, .8, 'Stand: Daten Januar bis März 2026. Code: dashboard/, src/export_serving.py, src/analyse_vollstaendigkeit.py.', 13, GREY)

    # 7 Speicher
    s = base(prs, 7, 'A', 'Speicher und Technologie: DuckDB, CSV, Parquet',
             'Zur Kritik an DuckDB, Stream und CSV: Für Laden, Bereinigen und Analysieren passt DuckDB gut. '
             'Es ist eine einzelne Datei, braucht keinen Server und beantwortet analytische Abfragen über '
             'Millionen Halte schnell. Aktuell sind es 95 Millionen Halte in einer Datei mit rund 16 '
             'Gigabyte. Stream heisst bei uns: Wir lesen das Monats-Zip und filtern es beim Lesen auf die '
             'Ostschweiz. Echtes Streaming brauchen wir nicht, weil die Ist-Daten einmal täglich erscheinen. '
             'CSV nutzen wir nur noch als komprimiertes Zwischenformat nach dem Filtern. Parquet nutzen wir '
             'schon für den Austausch in der Gruppe und für die Analysetabellen, für die Historie der 17 '
             'Monate ist es geplant. '
             'Für einen Live-Betrieb reicht DuckDB nicht, weil es nur einen schreibenden Prozess erlaubt. '
             'Dort sprechen viele gleichzeitige Leser, Abfragen pro Linie und verschachtelte Live-Daten für '
             'ein Dokumentmodell wie MongoDB oder für PostgreSQL. Entschieden ist das noch nicht. Bis zur '
             'finalen Abgabe laden wir dieselben Dokumente in MongoDB und messen drei Dashboard-Abfragen in '
             'beiden Systemen. Erst danach legen wir uns fest.', 70)
    panel(s, .55, 1.4, 6.0, 4.5, 'Heute: Verarbeitung und Analyse',
          '• DuckDB: eine Datei, kein Server, analytische Abfragen (95 Mio. Halte, rund 16 GB)\n'
          '• Stream: Monats-Zip beim Lesen filtern; echtes Streaming unnötig, Ist-Daten erscheinen täglich\n'
          '• CSV nur als gzip-Zwischenformat nach dem Filtern\n'
          '• Parquet: umgesetzt für Datenaustausch und Analysetabellen, für die Historie der 17 Monate geplant', 16)
    panel(s, 6.75, 1.4, 6.0, 4.5, 'Für den Live-Betrieb: Entscheid offen',
          '• DuckDB erlaubt nur einen schreibenden Prozess\n• Kriterien: Abfragemuster (pro Linie), Antwortzeit, gleichzeitige Zugriffe, Aktualisierungsrhythmus, Skalierung, Betrieb, Kenntnisse im Team\n'
          '• Bis Januar: drei Dashboard-Abfragen in DuckDB und MongoDB messen', 16)
    text(s, .55, 6.1, 12.2, .7, 'Quellen: docs/storage_evaluation.md (Abschnitt Teil 2), E-12 im Entscheidungsprotokoll. DuckDB Foundation (2026), MongoDB, Inc. (2026).', 13, GREY)

    # ---------------- Timon (Folien 8 bis 11) ----------------
    # 7 Lifecycle
    s = base(prs, 8, 'T', 'Lifecycle in Teil 2: Was bleibt, was kommt dazu',
             'Ich zeige jetzt unseren Data Engineering Lifecycle mit dem Stand von heute. Bei der Generation '
             'kommen die Ist-Daten der SBB, die Messwerte von MeteoSchweiz und neu die Wetterprognose '
             'dazu. Die Ist-Daten sind inzwischen nicht mehr drei, sondern 17 Monate. Bei der Ingestion laden '
             'wir die Ist-Daten monatsweise, filtern sie auf die Ostschweiz und speichern sie komprimiert. '
             'Jeder Tag wird im ingest_log protokolliert, das Laden lässt sich wiederholen. Neu kommt die '
             'tägliche Prognose-Archivierung. Die Storage-Schicht ist die DuckDB-Datei, dazu kommen Parquet '
             'und das Prognosearchiv. In der Transformation steckt der grösste Teil der Arbeit: die '
             'Bereinigung, der Join mit dem Wetter und neu die Slot-Tabelle. Das Serving ist die Prognose mit '
             'Baseline und zwei Modellen. Bei den Unterströmungen ändert sich vor allem die '
             'Orchestration: Statt manuell braucht die Prognose einen täglichen Ablauf. Umgesetzt sind '
             'Ingestion, Transformation und die Tests, geplant sind Slot-Tabelle, Modelle und Prognosearchiv.', 80)
    phases = [
        ('Generation', 'Ist-Daten v2, 13.7.2025 bis 30.11.2026\nSwissMetNet Messwerte (13 Stationen)\nLokalprognose MeteoSchweiz', 'umgesetzt, Prognose neu'),
        ('Ingestion', 'Python, Batch\nMonats-Zip, auf die Ostschweiz gefiltert\ningest_log pro Tag\nPrognose täglich archivieren', 'umgesetzt, Prognose geplant'),
        ('Storage', 'DuckDB-Datei (rund 16 GB)\nParquet für Historie\nPrognosearchiv', 'DuckDB umgesetzt, Rest geplant'),
        ('Transformation', 'Bereinigung Teil 2\nJoin mit Wetter\nHypothesentests\nSlot-Tabelle', 'umgesetzt, Slot-Tabelle geplant'),
        ('Serving', 'Baseline und 2 Modelle\nPrognose im Dashboard\nVergleich mit Ist-Daten', 'geplant (Option B)'),
    ]
    for i, (name, body, tag) in enumerate(phases):
        x = .55 + i * 2.47
        card(s, x, 1.35, 2.35, 3.6, fill=LIGHT, line=None)
        text(s, x + .12, 1.48, 2.15, .45, name, 16, GREEN, True)
        text(s, x + .12, 1.98, 2.15, 2.4, body, 13, NAVY, space=5)
        text(s, x + .12, 4.4, 2.15, .5, tag, 11, GREEN, True)
    card(s, .55, 5.1, 12.2, 1.7, fill=NAVY, line=None)
    text(s, .8, 5.2, 11.7, 1.55,
         'Unterströmungen\nData Management: Entscheidungsprotokoll E-01 bis E-16, Bilanz jeder Bereinigung · DataOps: idempotentes Laden, ingest_log, Ausschlussregeln im Code\n'
         'Orchestration: täglicher Ablauf (Prognose holen, Merkmale bilden, Modell anwenden) · Data Architecture: Speicherentscheid offen · Security: nur offene Daten',
         13, WHITE, space=4)

    # 8 Daten und Bereinigung
    s = base(prs, 9, 'T', 'Daten: 17 Monate und was von ihnen übrig bleibt',
             'Geladen haben wir die Ist-Daten vom 13. Juli 2025 bis zum 30. November 2026. Das sind 505 Tage '
             'mit zusammen 95 Millionen Halten. Davon fallen bei der Bereinigung etwas mehr als 22 Millionen weg. '
             'Der grösste Posten sind 14,5 Millionen Halte, bei denen die Ankunft nur geplant und nicht '
             'gemessen ist. Diese können wir nicht bewerten, ohne die Verspätung zu schätzen. Dann 5,7 '
             'Millionen Halte ohne Ankunftszeit. 1,8 Millionen Halte fallen weg, weil wir zwölf Betriebstage '
             'ganz ausgeschlossen haben, an denen grosse Betreiber stark untervertreten sind. Dazu kommen '
             'Ausfälle, Durchfahrten und 15 000 Halte mit unplausiblen Werten. Übrig bleiben 73 Millionen '
             'Halte. Nach dem Join mit den Wetterstationen sind es 72,7 Millionen in der Analysetabelle. '
             'Das ist rund das Sechsfache von Teil 1. Von 13 Wetterstationen sind zehn nutzbar, drei haben '
             'keine Niederschlagswerte.', 75)
    table(s, .55, 1.4, [4.6, 2.2], [
        ['Stufe der Bereinigung', 'Halte'],
        ['Geladen (505 Tage)', '95 034 640'],
        ['Ganzer Tag ausgeschlossen (12 Tage)', '1 825 410'],
        ['Betreiber-Totalausfall (kleine Betreiber)', '579'],
        ['Ankunftszeit fehlt', '5 711 947'],
        ['Ankunft nicht gemessen (Status)', '14 489 339'],
        ['Ausfall oder Durchfahrt', '8 857'],
        ['Unplausibel (−10 bis +60 Min.)', '14 668'],
        ['Behalten', '72 983 840'],
    ], size=13, row_h=.5, head_size=14)
    panel(s, 7.6, 1.4, 5.15, 4.5, 'Wetter-Join',
          '• 72 655 859 Halte in der Analysetabelle (Rest ohne Station oder Wetterwert)\n• 13 Wetterstationen, 10 mit Niederschlag und Temperatur\n'
          '• 2 540 von 2 587 Haltestellen einer Station zugeordnet\n• Schwelle für starken Niederschlag: 2,6 mm (Teil 1: 1,7 mm)\n'
          '• Teil 1: 11,6 Mio. Halte, jetzt rund das Sechsfache', 16)
    text(s, .55, 6.1, 12.2, .7, 'Regeln und Zahlen: E-15 im Entscheidungsprotokoll, src/transform.py (Schalter --bereinigung-teil2), docs/ergebnisse/ausschluss_*.csv.', 13, GREY)

    # 9 Probleme
    s = base(prs, 10, 'T', 'Probleme und wie wir mit ihnen umgehen',
             'Beim Laden und Prüfen der Daten sind fünf Probleme aufgetaucht. Erstens der Speicherplatz: '
             'Die 17 Monate brauchen rund 18 bis 24 Gigabyte. Ein USB-Stick wäre zu langsam gewesen, '
             'er schrieb im Schnitt nur 4 Megabyte pro Sekunde. Wir laden jetzt auf dem Mac, löschen jede '
             'Monatsdatei nach der Prüfung und speichern die gefilterten Tage komprimiert. Zweitens fehlen im '
             'Archiv einzelne Tage, der 1. bis 12. Juli 2025 und der 12. Oktober 2026. Wir lassen sie weg und '
             'dokumentieren das, weil wir keine Daten erfinden wollen. Drittens fehlen an manchen Tagen '
             'einzelne Betreiber, zum Beispiel PostAuto am 26. November 2026 mit rund 56 Prozent weniger Halten. '
             'Das hätte die Pünktlichkeit verfälscht. Wir schliessen solche Tage mit einer festen Regel aus: '
             'Liegt ein grosser Betreiber unter 70 Prozent seines üblichen Niveaus, fällt der ganze Tag weg, '
             'ausser an Feiertagen. Das betrifft zwölf Tage. Viertens enthalten die Rohdaten Zeitfehler bei '
             'Nachtfahrten, und fünftens fehlen bei drei Stationen die Niederschlagswerte. Fehlerhafte Zeiten '
             'korrigieren wir nicht, wir entfernen sie mit dem Plausibilitätsfenster.', 80)
    table(s, .55, 1.35, [2.5, 4.6, 5.1], [
        ['Problem', 'Befund', 'Umgang (Entscheid)'],
        ['Speicherplatz', '17 Monate: rund 18 bis 24 GB; USB-Stick nur 4,3 MB/s', 'Laden auf dem Mac, Monats-Zip nach Prüfung löschen, gzip-CSV (E-12)'],
        ['Lücken im Archiv', '1. bis 12.7.2025 und 12.10.2026 fehlen; Juli 2025 ohne Spalte SLOID', 'Tage weglassen und dokumentieren, SLOID optional (E-15)'],
        ['Betreiber-Lücken', 'z. B. PostAuto am 26.11.2026 rund 56 % weniger Halte', '12 Tage ganz ausgeschlossen, Regel < 70 % des üblichen Niveaus; kleine Betreiber nur ihre Tage (E-15)'],
        ['Zeitfehler in den Rohdaten', 'Nachtfahrten: Ist-Datum einen Tag zu früh', 'Nicht korrigieren, mit Plausibilitätsfenster −10 bis +60 Min. entfernen (E-15)'],
        ['Wetterstationen', '3 von 13 Stationen ohne Niederschlag und Temperatur', 'Nächste geeignete Station innerhalb 30 km und 500 m Höhendifferenz'],
    ], size=14, row_h=.9, head_size=15)

    # 10 Wetter und Zielvariable
    s = base(prs, 11, 'T', 'Wetter und Zielvariable: zwei Entscheide',
             'Zwei Entscheide prägen die Prognose. Der erste betrifft das Wetter. Zum Trainieren nutzen wir '
             'gemessene Werte, denn sie sind lückenlos und einheitlich. Im Betrieb bekommt das Modell aber die '
             'Wetterprognose von MeteoSchweiz, und die hat Fehler. Das kann die Güte senken. Deshalb archivieren '
             'wir die Prognose ab sofort täglich, damit wir diese Lücke später messen können. Schnee und Frost '
             'leiten wir aus Niederschlag und Temperatur ab, weil die Prognose keine Schneehöhe liefert. '
             'Der zweite Entscheid betrifft die Zielvariable. Ein Modell lernt aus Zeilen. Unsere Zeile ist ein '
             'Slot, also eine Linie an einer Station in einer Stunde eines Tages. In einem Slot gibt es '
             'viele Halte. Statt einen Anteil vorherzusagen, bilden wir pro Slot zwei Zeilen: eine für die '
             'verspäteten Halte, gewichtet mit ihrer Anzahl, eine für die pünktlichen. Das Modell gibt dann '
             'direkt die Wahrscheinlichkeit aus, dass ein Halt mindestens drei Minuten verspätet ist. Das ist '
             'genau die Zahl, die die Pendlerin im Dashboard sieht.', 80)
    panel(s, .55, 1.4, 6.0, 4.4, 'Wetter: Messwerte oder Prognose?',
          '• Training mit gemessenem Wetter (SwissMetNet): lückenlos, einheitlich\n• Betrieb mit der Lokalprognose von MeteoSchweiz, dieselben Merkmale\n'
          '• Risiko: Prognosefehler kann die Güte senken\n• Darum Prognosearchiv ab sofort, die Lücke wird später messbar\n'
          '• Schnee und Frost aus Niederschlag und Temperatur abgeleitet', 16)
    panel(s, 6.75, 1.4, 6.0, 4.4, 'Zielvariable: gewichtete Klassifikation',
          '• Zeile = Slot: Linie × Station × Datum × Stunde, dazu Wochentag und Feiertag\n• Pro Slot zwei Zeilen: y = 1 (Gewicht: verspätete Halte), y = 0 (Gewicht: pünktliche Halte)\n'
          '• Ausgabe = Wahrscheinlichkeit «Halt mindestens 3 Min. verspätet»\n• Gleiche Grösse wie Baseline und Anzeige im Dashboard', 16)
    text(s, .55, 6.0, 12.2, .8, 'Verworfen: Label «Anteil verspäteter Halte ≥ x %» (willkürliche Schwelle) und Regression auf den Anteil (ROC-AUC und PR-AUC entfielen). Begründungen: E-07, E-09, E-14.', 14, GREY)

    # ---------------- Enis (Folien 11 bis 15) ----------------
    # 11 Forschungsfrage
    s = base(prs, 12, 'E', 'Forschungsfrage: von Teil 1 zu Teil 2',
             'Jetzt zur Forschungsfrage. In Teil 1 war sie rein beschreibend: Wie stark beeinflusst das Wetter '
             'die Pünktlichkeit, und unterscheidet sich der Effekt nach Verkehrsmittel und Tageszeit? Das '
             'beantwortet aber nicht, was eine Pendlerin damit anfangen soll. Die Rückmeldung der Dozentin war, '
             'dass der Nutzen nur mit Prognosen entsteht. Darum lautet die Hauptfrage jetzt: Wie zuverlässig '
             'lässt sich das Verspätungsrisiko für die nächsten drei Tage vorhersagen, und welchen Beitrag '
             'leistet die Wetterprognose dazu? Die alte Frage haben wir nicht gestrichen, sie ist Unterfrage '
             'eins und beantwortet. Dazu kommen drei Unterfragen: ob Wettermerkmale die Prognose gegenüber '
             'einer Baseline verbessern, ab welchem Anteil gemessener Ankünfte ein Linienvergleich '
             'sinnvoll ist und welcher Speicher die Dashboard-Abfragen am besten beantwortet.', 65)
    card(s, .55, 1.35, 5.4, 2.6, fill=LIGHT, line=None)
    text(s, .8, 1.45, 5.0, .4, 'Teil 1: Frage', 16, GREEN, True)
    text(s, .8, 1.95, 5.0, 2.0, 'Wie stark beeinflusst das Wetter die Pünktlichkeit des öffentlichen Verkehrs in der Ostschweiz, und unterscheidet sich der Effekt nach Verkehrsmittel und Tageszeit?', 13, NAVY)
    arrow = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(6.05), Inches(2.45), Inches(.8), Inches(.5))
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = RGBColor.from_string(GREEN)
    arrow.line.fill.background()
    card(s, 6.95, 1.35, 5.8, 2.6, fill=LIGHT, line=None)
    text(s, 7.2, 1.45, 5.3, .4, 'Teil 2: Hauptfrage', 16, GREEN, True)
    text(s, 7.2, 1.95, 5.3, 2.0, 'Wie zuverlässig lässt sich das Verspätungsrisiko im Regionalverkehr der Ostschweiz für Pendlerinnen und Pendler für die nächsten drei Tage vorhersagen, und welchen Beitrag leistet die Wetterprognose dazu?', 13, NAVY)
    table(s, .55, 4.2, [.7, 11.5], [
        ['', 'Unterfragen'],
        ['1', 'Wie stark beeinflusst das Wetter die Pünktlichkeit, und unterscheidet sich der Effekt nach Verkehrsmittel und Tageszeit? (Teil 1, H1 bis H3)'],
        ['2', 'Verbessern Wettermerkmale die Prognose gegenüber einer Baseline ohne Wetter? (H5, H6)'],
        ['3', 'Ab welchem Anteil gemessener Ankünfte ist ein Linienvergleich sinnvoll? (H4)'],
        ['4', 'Welcher Speicher beantwortet die Dashboard-Abfragen am besten?'],
    ], size=12, row_h=.46, head_size=13)
    text(s, .55, 6.55, 12.2, .4, 'Herleitung: E-11 im Entscheidungsprotokoll.', 12, GREY)

    # 12 Hypothesen
    s = base(prs, 13, 'E', 'Hypothesen: was blieb, was neu ist, und warum',
             'Die Hypothesen H1 bis H3 aus Teil 1 haben wir im Wortlaut nicht verändert. So lassen sich Teil 1 und '
             'Teil 2 direkt vergleichen. Wir testen sie aber neu auf dem ganzen Zeitraum. H4 bis H6 sind neu, '
             'und jede prüft einen Entscheid im Lifecycle. H4 beantwortet die Frage aus dem Kolloquium, wie '
             'vollständig die Ankünfte gemessen sein müssen: Eine Linie gilt als vergleichbar, wenn mindestens '
             '80 Prozent ihrer Ankünfte gemessen sind. Der Anteil hängt am Betreiber, bei PostAuto waren es '
             'in Teil 1 97,6 Prozent, beim Stadtbus St. Gallen nur 12,6 Prozent. H5 prüft den Kern von Option B: '
             'Verbessern Wettermerkmale die Prognose gegenüber der Baseline? Das messen wir mit Brier-Score '
             'und PR-AUC im Testzeitraum. H6 prüft, ob die Aussage gleich bleibt, wenn wir auf Slot-Ebene '
             'statt auf Halt-Ebene auswerten. Eine Änderung gab es bei den Nummern: Das frühere H5 über die '
             'Robustheit der Stationszuordnung entfällt, weil es für die Prognose nicht mehr zentral ist.', 75)
    table(s, .55, 1.3, [.7, 6.2, 1.2, 4.1], [
        ['Nr.', 'Hypothese', 'Herkunft', 'Änderung und Grund'],
        ['H1', 'Bei starkem Niederschlag ist die mittlere Verspätung höher als sonst.', 'Teil 1', 'Wortlaut unverändert, Test auf 17 Monate wiederholt'],
        ['H2', 'Der Effekt von H1 ist beim Bus stärker als bei der Bahn.', 'Teil 1', 'wie H1'],
        ['H3', 'Der Effekt von H1 ist in der Hauptverkehrszeit stärker als ausserhalb.', 'Teil 1', 'wie H1'],
        ['H4', 'Eine Linie ist vergleichbar, wenn mindestens 80 % ihrer Ankünfte gemessen sind (Status REAL).', 'neu', 'Frage 2 im Kolloquium; Messanteil hängt am Betreiber (Teil 1: PostAuto 97,6 %, Stadtbus SG 12,6 %)'],
        ['H5', 'Wettermerkmale verbessern die Vorhersage «Slot ≥ 3 Min. verspätet» gegenüber einer Baseline ohne Wetter (Brier-Score, PR-AUC, Test Okt./Nov. 2026).', 'neu', 'Kern von Option B; ersetzt das frühere H5 (Stationszuordnung)'],
        ['H6', 'Die Aussage zu H1 und zur Modellgüte bleibt gleich auf Slot- statt Halt-Ebene.', 'neu', 'Aggregat gegen Einzelhalte'],
    ], size=12, row_h=.74, head_size=13)
    text(s, .55, 6.5, 12.2, .45, 'Warum so: H1 bis H3 bleiben vergleichbar, H4 bis H6 prüfen unsere Lifecycle-Entscheide (E-13).', 13, GREY)

    # 13 Ergebnisse H1 bis H3
    s = base(prs, 14, 'E', 'Ergebnisse H1 bis H3 auf 17 Monaten',
             'Wir haben H1 bis H3 mit denselben Tests wie in Teil 1 auf 72,7 Millionen Halten wiederholt. H1 '
             'bestätigt sich: Bei starkem Niederschlag sind die Halte im Mittel 0,22 Minuten später, also '
             'rund 13 Sekunden, praktisch derselbe Wert wie in Teil 1. Der Anteil der Halte mit mindestens '
             'drei Minuten Verspätung steigt von 12,9 auf 16,4 Prozent. Bei H2 und H3 sehen wir Neues. H2 '
             'ist jetzt nicht gestützt, aber mit umgekehrter Richtung: Bei der Bahn ist der Effekt mit '
             '0,46 Minuten stärker als beim Bus mit 0,19. In Teil 1 gab es keinen Unterschied. H3 ist '
             'jetzt gestützt: In der Hauptverkehrszeit ist der Effekt mit 0,37 Minuten grösser als '
             'ausserhalb mit 0,11. In Teil 1 war es umgekehrt. Alle Effekte sind klein, die Modelle erklären '
             'nur ein bis zwei Prozent der Streuung. Warum sich H3 gedreht hat, haben wir nicht geprüft. '
             'Möglich sind der längere Zeitraum, die höhere Schwelle für starken Niederschlag und die neue '
             'Bereinigung.', 70)
    table(s, .55, 1.35, [1.0, 2.6, 2.5], [
        ['', 'Teil 1 (3 Monate)', 'Teil 2 (17 Monate)'],
        ['H1', '+0,22 Min., r = 0,07', '+0,22 Min., r = 0,06: gestützt'],
        ['H2', 'Interaktion rund 0 (kein Unterschied)', 'Interaktion −0,27 Min.: nicht gestützt, Bahn stärker'],
        ['H3', 'Interaktion −0,06 Min.: nicht gestützt', 'Interaktion +0,27 Min.: gestützt'],
    ], size=12, row_h=.95, head_size=13)
    cd = CategoryChartData()
    cd.categories = ['Bus', 'Bahn', 'HVZ', 'NVZ']
    cd.add_series('Mehrverspätung (Min.)', (0.19, 0.46, 0.37, 0.11))
    gframe = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6.9), Inches(1.3), Inches(5.9), Inches(3.9), cd)
    chart = gframe.chart
    chart.has_legend = False
    chart.has_title = True
    chart.chart_title.text_frame.text = 'Mehrverspätung bei starkem Niederschlag (Min.)'
    chart.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    chart.chart_title.text_frame.paragraphs[0].font.bold = True
    chart.chart_title.text_frame.paragraphs[0].font.color.rgb = RGBColor.from_string(NAVY)
    plot = chart.plots[0]
    plot.gap_width = 70
    plot.has_data_labels = True
    plot.data_labels.number_format = '0.00'
    plot.data_labels.number_format_is_linked = False
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    plot.data_labels.font.size = Pt(13)
    plot.data_labels.font.color.rgb = RGBColor.from_string(NAVY)
    plot.series[0].format.fill.solid()
    plot.series[0].format.fill.fore_color.rgb = RGBColor.from_string(GREEN)
    chart.category_axis.tick_labels.font.size = Pt(13)
    chart.value_axis.visible = False
    chart.value_axis.has_major_gridlines = False
    # Beschriftung mit Dezimalkomma setzen (Zahlenformat der Anzeige haengt sonst vom Rechner ab)
    for point, wert in enumerate(('0,19', '0,46', '0,37', '0,11')):
        frame = plot.series[0].points[point].data_label.text_frame
        frame.text = wert
        frame.paragraphs[0].font.size = Pt(14)
        frame.paragraphs[0].font.bold = True
        frame.paragraphs[0].font.color.rgb = RGBColor.from_string(NAVY)
        plot.series[0].points[point].data_label.position = XL_LABEL_POSITION.OUTSIDE_END
    text(s, .55, 5.35, 12.2, 1.5,
         'Alle Effekte sind klein (R² der Interaktionsmodelle 1 bis 2 %). Die Halte sind nicht unabhängig, die p-Werte (< 10⁻³⁰⁰) sagen darum wenig; wichtig sind Effektgrösse und Konfidenzintervall.\n'
         'Warum sich H3 gegenüber Teil 1 gedreht hat, ist nicht geprüft (Zeitraum, Schwelle 2,6 statt 1,7 mm, Bereinigung). Dazu E-16.', 14, GREY, space=6)

    # 14 Finales Ziel
    s = base(prs, 15, 'E', 'Finales Ziel für die Abgabe am 13.1.2027',
             'Bis zur finalen Abgabe am 13. Januar wollen wir einen Prototyp haben, der den ganzen Lifecycle '
             'abdeckt. Die Slot-Tabelle ist gebaut, die Baseline und die zwei Modelle sind auf dem Testzeitraum '
             'von Oktober und November 2026 ausgewertet, und wir können H5 und H6 beantworten. Die Prognose '
             'wird im Dashboard pro Linie angezeigt. Dazu gehört das Konzept für den Live-Betrieb, das die '
             'Dozentin verlangt hat: Täglich wird die Wetterprognose geholt, werden die Merkmale gebildet, '
             'wird das Modell angewendet und das Ergebnis im Dashboard gezeigt. Später wird die Prognose mit '
             'den eingetroffenen Ist-Daten verglichen. Beim Speicher messen wir DuckDB gegen MongoDB und '
             'entscheiden danach. Die vollständigen Daten stellen wir per Link bereit.', 50)
    panel(s, .55, 1.4, 6.0, 4.9, 'Was wir abgeben wollen',
          '• Slot-Tabelle mit Merkmalen\n• Baseline und zwei Modelle, ausgewertet auf Okt./Nov. 2026\n• Antworten auf H5 und H6 und auf die Hauptfrage\n'
          '• Prognose pro Linie im Dashboard\n• Speichervergleich DuckDB gegen MongoDB, mit Messung\n• Daten per Link, README und Code nachvollziehbar', 16)
    card(s, 6.75, 1.4, 6.0, 4.9, fill=LIGHT, line=None)
    text(s, 7.0, 1.55, 5.5, .44, 'Täglicher Ablauf im Live-Betrieb', 17, GREEN, True)
    steps = ['1  Wetterprognose holen und archivieren', '2  Merkmale bilden', '3  Modell anwenden', '4  Prognose im Dashboard zeigen']
    for i, step in enumerate(steps):
        card(s, 7.0, 2.2 + i * .8, 5.5, .62, fill=WHITE, line=GREEN)
        text(s, 7.2, 2.28 + i * .8, 5.1, .5, step, 14, NAVY, True)
    text(s, 7.0, 5.5, 5.5, .8, 'Später: Prognose mit den eingetroffenen Ist-Daten vergleichen.', 13, GREY)
    text(s, .55, 6.45, 12.2, .4, 'Plan: docs/plan_option_b.md, Lifecycle: docs/lifecycle.md.', 12, GREY)

    # 15 Noch zu tun und Risiken
    s = base(prs, 16, 'E', 'Was dafür noch fehlt, und die Risiken',
             'Was noch fehlt, ist vor allem das Modellieren. Wir müssen die Slot-Tabelle bauen, die Baseline und die '
             'beiden Modelle trainieren und auswerten, die Wetterprognose als Eingabe anbinden und das '
             'Prognosearchiv fortführen. Daneben messen wir den Speicher, stellen die Daten bereit und '
             'bringen die Folien auf den Endstand. Ehrlich einordnen müssen wir vier Risiken. Das Wettersignal '
             'ist schwach. Es kann sein, dass das Wetter die Prognose gegenüber der Baseline nicht '
             'verbessert. Das wäre auch ein Ergebnis, das wir offen berichten. Zweitens lernt das Modell mit '
             'Messwerten, im Betrieb bekommt es Prognosen mit Fehlern. Drittens bleiben Lücken bei einzelnen '
             'Betreibern, die wir nicht erklären können. Und viertens bleibt die Drehung bei H3 '
             'ungeklärt. Danke für die Aufmerksamkeit, wir freuen uns auf die Fragen.', 45)
    panel(s, .55, 1.4, 6.0, 4.9, 'Noch zu tun',
          '• Slot-Tabelle und Merkmale bilden\n• Baseline und zwei Modelle trainieren, auf Okt./Nov. 2026 auswerten\n• H5 und H6 beantworten\n'
          '• Wetterprognose als Eingabe anbinden, Prognosearchiv fortführen\n• Speicher messen: DuckDB gegen MongoDB\n• Daten per Link bereitstellen, Folien und Konzept finalisieren', 16)
    panel(s, 6.75, 1.4, 6.0, 4.9, 'Risiken',
          '• Schwaches Wettersignal (r rund 0,06): «Wetter verbessert die Prognose nicht» wäre auch ein Ergebnis\n'
          '• Training mit Messwerten, Betrieb mit Prognosen: die Güte kann sinken\n'
          '• Datenlücken einzelner Betreiber, Ursache ungeklärt\n• Drehung von H3 gegenüber Teil 1 ungeklärt', 16)

    # ---------------- Anhang ----------------
    # 16 Entscheide im Ueberblick
    s = base(prs, 17, 'T', 'Anhang: Entscheide im Überblick (E-01 bis E-16)',
             'Anhangfolie für Rückfragen. Alle Entscheide mit Begründung und den verworfenen Alternativen stehen im '
             'Entscheidungsprotokoll im Repository.', 0)
    table(s, .55, 1.3, [1.0, 5.0], [
        ['Nr.', 'Entscheid'],
        ['E-01', 'Zielgruppe: Pendlerinnen und Pendler'],
        ['E-02', 'Serving Option B, Auslieferung im Dashboard'],
        ['E-03', 'Prognosehorizont höchstens 3 Tage'],
        ['E-04', 'Mehr Daten: 17 Monate statt 3'],
        ['E-05', 'Aufteilung nach Zeit, nicht zufällig'],
        ['E-06', 'Frage zum Modell: Verbessert Wetter die Prognose?'],
        ['E-07', 'Wetter: Training Messwerte, Betrieb Prognose'],
        ['E-08', 'Baseline, logistische Regression, Gradient Boosting'],
    ], size=12, row_h=.55, head_size=13)
    table(s, 6.75, 1.3, [1.0, 5.0], [
        ['Nr.', 'Entscheid'],
        ['E-09', 'Prognoseebene: Slot (Linie × Stunde × Wochentag)'],
        ['E-10', 'Training Jul. 2025 bis Feb. 2026, Test Okt./Nov. 2026'],
        ['E-11', 'Forschungsfrage auf Prognose ausgerichtet'],
        ['E-12', 'Speicher: Mac, Zip löschen, gzip-CSV'],
        ['E-13', 'Hypothesen H1 bis H6, H1 bis H3 neu testen'],
        ['E-14', 'Zielvariable: gewichtete Klassifikation'],
        ['E-15', 'Testlauf, Datenqualität, Ausschlussregeln'],
        ['E-16', 'H1 bis H3 auf 17 Monaten wiederholt'],
    ], size=12, row_h=.55, head_size=13)
    text(s, .55, 6.4, 12.2, .45, 'Quelle: docs/entscheidungsprotokoll.md', 12, GREY)

    # 17 Quellen
    s = base(prs, 18, 'T', 'Quellen (Anhang)', 'Quellenfolie für den Anhang.', 0)
    refs = [
        'Bundesamt für Meteorologie und Klimatologie MeteoSchweiz. (2026). Local forecast data. MeteoSwiss Open Data. https://opendatadocs.meteoswiss.ch/e-forecast-data/e4-local-forecast-data',
        'SBB AG. (o. J.). So misst die SBB die Pünktlichkeit [Webseite]. https://company.sbb.ch/de/unternehmen/verantwortung/kunden/puenktlichkeit.html',
        'Reis, J., & Housley, M. (2022). Fundamentals of data engineering. O’Reilly Media.',
        'DuckDB Foundation. (2026). DuckDB documentation. https://duckdb.org/docs/',
        'MongoDB, Inc. (2026). MongoDB manual: Data modeling. https://www.mongodb.com/docs/manual/data-modeling/',
        'Weitere Quellen (Ist-Daten v2, SwissMetNet, Statistik-Software): siehe Quellenprofile und README im Repository.',
    ]
    for i, ref in enumerate(refs):
        text(s, .55, 1.3 + i * .95, 12.2, .9, ref, 14, NAVY)

    path = out_dir() / 'kolloquium_gruppe4_teil2.pptx'
    prs.save(path)
    print('gespeichert:', path)


if __name__ == '__main__':
    main()
