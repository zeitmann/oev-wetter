/*
 * Dashboard Gruppe 4 (Serving, Teil 2): Wetter und Puenktlichkeit im OeV Ostschweiz.
 *
 * Liest window.DASHBOARD_DATA (erzeugt von src/export_serving.py) und baut alle
 * Ansichten im Browser auf. Keine externen Bibliotheken; Diagramme sind einfaches SVG.
 * Texte aus den Daten werden immer mit textContent eingefuegt (nie innerHTML),
 * damit Linien- oder Haltestellennamen nicht als HTML interpretiert werden.
 *
 * Quellen (APA 7):
 * MDN contributors. (2026). SVG: Scalable Vector Graphics. Mozilla.
 *     https://developer.mozilla.org/en-US/docs/Web/SVG
 * MDN contributors. (2026). ARIA: radio role. Mozilla.
 *     https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Roles/radio_role
 */
(function () {
  'use strict';

  const D = window.DASHBOARD_DATA;
  if (!D) {
    document.querySelector('main').textContent =
      'Keine Daten gefunden. Bitte zuerst python src/export_serving.py ausführen.';
    return;
  }

  /* ---------- Hilfsfunktionen: Zahlen im Schweizer Format ---------- */

  // Tausender mit Apostroph (11’626’929), Dezimalkomma (0,22), wie in den Folien verlangt.
  function ganz(n) {
    return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '’');
  }
  function dez(x, stellen) {
    const s = Math.abs(x).toFixed(stellen).replace('.', ',');
    return (x < 0 ? '−' : '') + s;
  }
  function prozent(x, stellen) {
    return x == null ? '–' : dez(x * 100, stellen == null ? 1 : stellen) + ' %';
  }
  function mio(n) {
    return dez(n / 1e6, n >= 1e8 ? 1 : 2) + ' Mio.';
  }
  function pwert(p) {
    return p < 0.001 ? '< 0,001' : dez(p, 3);
  }
  function datum(iso) {
    const [j, m, t] = iso.slice(0, 10).split('-');
    return Number(t) + '.' + Number(m) + '.' + j;
  }

  // Kleiner DOM-Helfer: Element mit Klasse und Text anlegen.
  function el(tag, klasse, text) {
    const e = document.createElement(tag);
    if (klasse) e.className = klasse;
    if (text != null) e.textContent = text;
    return e;
  }
  const SVG = 'http://www.w3.org/2000/svg';
  function svgEl(tag, attrs, text) {
    const e = document.createElementNS(SVG, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }

  /* ---------- Tooltip (Hover und Tastaturfokus) ---------- */

  const tip = document.getElementById('tooltip');
  function zeigeTip(ereignis, wert, text) {
    tip.replaceChildren(el('strong', null, wert), el('span', null, text));
    tip.hidden = false;
    // Position: bei Maus am Zeiger, bei Tastatur am Element.
    const r = ereignis.target.getBoundingClientRect();
    const x = ereignis.clientX || r.right;
    const y = ereignis.clientY || r.top;
    tip.style.left = Math.min(x + 12, window.innerWidth - 270) + 'px';
    tip.style.top = (y + 14) + 'px';
  }
  function versteckeTip() { tip.hidden = true; }
  function mitTip(knoten, wert, text) {
    knoten.setAttribute('tabindex', '0');
    knoten.setAttribute('aria-label', text + ': ' + wert);
    knoten.addEventListener('pointermove', (e) => zeigeTip(e, wert, text));
    knoten.addEventListener('pointerleave', versteckeTip);
    knoten.addEventListener('focus', (e) => zeigeTip(e, wert, text));
    knoten.addEventListener('blur', versteckeTip);
  }

  /* ---------- Platzhalter im Text fuellen ---------- */

  const L = D.lifecycle;
  const platzhalter = {
    analyse_halte: ganz(L.analyse_halte),
    zeitraum: datum(D.meta.zeitraum_von) + ' bis ' + datum(D.meta.zeitraum_bis),
    q90: dez(D.meta.niederschlag_q90_mm, 1),
    min_zelle: ganz(D.meta.min_halte_zelle),
    erstellt: datum(D.meta.erstellt) + ', ' + D.meta.erstellt.slice(11, 16) + ' Uhr',
  };
  document.querySelectorAll('[data-wert]').forEach((s) => {
    s.textContent = platzhalter[s.dataset.wert] || '';
  });

  // Umschalter (role=radio) einheitlich behandeln; Pfeiltasten wechseln wie bei Radiobuttons.
  function segment(knoten, attr, beiWechsel) {
    const knoepfe = Array.from(knoten.querySelectorAll('button'));
    function waehle(b) {
      knoepfe.forEach((k) => {
        k.setAttribute('aria-checked', String(k === b));
        k.tabIndex = k === b ? 0 : -1;
      });
      beiWechsel(b.dataset[attr]);
    }
    knoepfe.forEach((b, i) => {
      b.tabIndex = b.getAttribute('aria-checked') === 'true' ? 0 : -1;
      b.addEventListener('click', () => waehle(b));
      b.addEventListener('keydown', (e) => {
        if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
        const n = knoepfe[(i + (e.key === 'ArrowRight' ? 1 : knoepfe.length - 1)) % knoepfe.length];
        n.focus();
        waehle(n);
      });
    });
  }

  /* =========================================================
   * 1. Meine Linie (Anwendungsfall Pendler)
   * ========================================================= */

  const KLASSEN = [
    { key: 'normal', titel: 'Normales Wetter', farbe: 'var(--serie1)', wort: 'normalem Wetter' },
    { key: 'stark', titel: 'Starker Niederschlag', farbe: 'var(--serie2)', wort: 'starkem Niederschlag' },
    { key: 'schnee', titel: 'Schnee oder Frost', farbe: 'var(--serie3)', wort: 'Schnee oder Frost' },
  ];
  const linien = D.linien;
  const zustand = { linie: null, zeit: 'alle' };

  function linienName(l) {
    return l.verkehrsmittel === 'Bahn' ? l.linie : 'Bus ' + l.linie;
  }
  function linienLabel(l) {
    return linienName(l) + ' · ' + l.betreiber;
  }

  // Suche: zuerst exakte Linientreffer, dann Linien, die so beginnen, dann Haltestellen.
  function suche(text) {
    const q = text.trim().toLowerCase();
    if (!q) return [];
    const punkte = (l) => {
      const name = l.linie.toLowerCase();
      if (name === q) return 3;
      if (name.startsWith(q)) return 2;
      if (l.haltestellen.some((h) => h.toLowerCase().includes(q))) return 1;
      if (l.betreiber.toLowerCase() === q) return 1;
      return 0;
    };
    return linien.map((l) => [punkte(l), l]).filter((x) => x[0] > 0)
      .sort((a, b) => b[0] - a[0] || b[1].analyse_halte - a[1].analyse_halte)
      .map((x) => x[1]);
  }

  const trefferListe = document.getElementById('treffer');
  function zeigeTreffer(liste) {
    trefferListe.replaceChildren();
    liste.slice(0, 12).forEach((l) => {
      const li = el('li');
      const b = el('button', null, linienLabel(l));
      b.type = 'button';
      b.setAttribute('role', 'option');
      b.setAttribute('aria-selected', String(zustand.linie === l));
      b.title = l.strecke || '';
      b.addEventListener('click', () => { zustand.linie = l; zeigeTreffer(liste); zeigeLinie(); });
      li.appendChild(b);
      trefferListe.appendChild(li);
    });
    if (liste.length > 12) trefferListe.appendChild(el('li', 'mehr', '+ ' + (liste.length - 12) + ' weitere, genauer suchen'));
    if (liste.length === 0 && document.getElementById('suche').value.trim()) {
      trefferListe.appendChild(el('li', 'mehr', 'Keine Linie gefunden.'));
    }
  }

  // Qualitaetsstatus: Symbol + Text, Farbe nie allein.
  function statusBadge(q) {
    const anteil = prozent(q.real_anteil, 0);
    if (q.vergleichbar) return el('span', 'status gut', '✓ Genug Messdaten (' + anteil + ' gemessen)');
    if (q.real_anteil >= 0.5) return el('span', 'status warnung', '! Teilweise gemessen (' + anteil + ')');
    return el('span', 'status kritisch', '✕ Kaum Messdaten (' + anteil + ' gemessen)');
  }

  // Empfehlung in einem Satz: Unterschied der schlechtesten Wetterklasse zu normalem Wetter.
  function empfehlung(l, k) {
    if (!l.qualitaet.vergleichbar) {
      return 'Für diese Linie wurden nur wenige Ankünfte gemessen. Die Werte sind höchstens ein grober Hinweis.';
    }
    const basis = k.normal.verspaetet_anteil;
    const kandidaten = KLASSEN.slice(1).filter((c) => k[c.key].verspaetet_anteil != null);
    if (basis == null || kandidaten.length === 0) {
      return 'Für schlechtes Wetter gibt es auf dieser Linie zu wenige Halte für eine Aussage.';
    }
    const schlimmste = kandidaten.reduce((a, b) => (k[b.key].verspaetet_anteil > k[a.key].verspaetet_anteil ? b : a));
    const diff = (k[schlimmste.key].verspaetet_anteil - basis) * 100;
    const reserve = Math.max(1, Math.ceil(k[schlimmste.key].p90_min));
    if (diff < 2) {
      return 'Das Wetter macht auf dieser Linie kaum einen Unterschied (höchstens ' + dez(Math.max(diff, 0), 1) +
        ' Prozentpunkte mehr verspätete Halte). Früher loszugehen lohnt sich nicht.';
    }
    if (diff < 5) {
      return 'Bei ' + schlimmste.wort + ' ist die Linie etwas häufiger verspätet (+' + dez(diff, 1) +
        ' Prozentpunkte). Eine Reserve von etwa ' + reserve + ' Minuten genügt in 9 von 10 Fällen.';
    }
    return 'Bei ' + schlimmste.wort + ' ist die Linie deutlich häufiger verspätet (+' + dez(diff, 1) +
      ' Prozentpunkte). Planen Sie rund ' + reserve + ' Minuten Reserve ein oder nehmen Sie einen Kurs früher.';
  }

  function zeigeLinie() {
    const karte = document.getElementById('linienkarte');
    const l = zustand.linie;
    karte.replaceChildren();
    if (!l) return;
    const k = l.kennzahlen[zustand.zeit];

    const kopf = el('div', 'linienkopf');
    const titel = el('div');
    titel.appendChild(el('h3', null, linienName(l) + ' (' + l.betreiber_alle + ')'));
    titel.appendChild(el('p', 'strecke', (l.strecke ? l.strecke + ' · ' : '') + 'Kanton ' + l.kantone.join(', ')));
    kopf.append(titel, statusBadge(l.qualitaet));
    karte.appendChild(kopf);

    // Drei Kacheln: Anteil verspaeteter Halte je Wetterklasse, dazu Reserve und Fallzahl.
    const kacheln = el('div', 'kacheln');
    KLASSEN.forEach((c) => {
      const w = k[c.key];
      const kachel = el('div', 'kachel');
      kachel.style.setProperty('--farbe', c.farbe);
      kachel.appendChild(el('p', 'titel', c.titel));
      if (w.verspaetet_anteil == null) {
        kachel.appendChild(el('p', 'wert', '–'));
        kachel.appendChild(el('p', 'einheit', 'zu wenig Daten'));
      } else {
        kachel.appendChild(el('p', 'wert', prozent(w.verspaetet_anteil)));
        kachel.appendChild(el('p', 'einheit', 'der Halte ab 3 Min. verspätet'));
        kachel.appendChild(el('p', 'reserve', 'Reserve: ' + dez(w.p90_min, 1) + ' Min. (9 von 10 Halten)'));
      }
      kachel.appendChild(el('p', 'n', 'aus ' + ganz(w.n) + ' gemessenen Halten'));
      kacheln.appendChild(kachel);
    });
    karte.appendChild(kacheln);
    karte.appendChild(el('p', 'empfehlung', empfehlung(l, k)));
    const zeitText = { alle: 'ganzer Tag', hvz: 'Hauptverkehrszeit', nvz: 'übrige Zeit' }[zustand.zeit];
    karte.appendChild(el('p', 'klein-text', 'Zeitraum: ' + zeitText + ', Januar bis März 2026. Haltestellen der Linie: ' +
      l.haltestellen.length + '.'));
  }

  const sucheFeld = document.getElementById('suche');
  sucheFeld.addEventListener('input', () => {
    const t = suche(sucheFeld.value);
    // Bei genau einem eindeutigen Treffer gleich anzeigen.
    if (t.length > 0 && t[0].linie.toLowerCase() === sucheFeld.value.trim().toLowerCase()) {
      zustand.linie = t[0];
      zeigeLinie();
    }
    zeigeTreffer(t);
  });
  segment(document.querySelector('#linie .segment'), 'zeit', (z) => { zustand.zeit = z; zeigeLinie(); });

  // Startansicht: meistgenutzte Bahnlinie, damit die Karte nicht leer ist.
  zustand.linie = linien.filter((l) => l.verkehrsmittel === 'Bahn')
    .sort((a, b) => b.analyse_halte - a.analyse_halte)[0];
  zeigeLinie();

  /* =========================================================
   * 2. Bahn und Bus: H1 bis H3 mit und ohne Linienfilter
   * ========================================================= */

  const GRUPPEN = [
    ['H1: starker Niederschlag', 'Alle Halte'], ['Bahn', 'Bahn'], ['Bus', 'Bus'],
    ['HVZ', 'Hauptverkehrszeit'], ['NVZ', 'Übrige Zeit'],
  ];

  // Gruppiertes horizontales Balkendiagramm: pro Gruppe zwei Balken (ohne / mit starkem Niederschlag).
  function balkenGruppiert(ziel, zeilen, serien) {
    ziel.replaceChildren();
    const leg = el('div', 'legende');
    serien.forEach((s) => { const sp = el('span', null, s.name); sp.style.setProperty('--farbe', s.farbe); leg.appendChild(sp); });
    ziel.appendChild(leg);
    const breite = Math.max(ziel.clientWidth || 640, 300), links = breite < 480 ? 110 : 140, rechts = 56, balken = 14, luecke = 2, gruppenAbstand = 16;
    const hoehe = zeilen.length * (serien.length * (balken + luecke) + gruppenAbstand) + 24;
    const max = Math.max(...zeilen.flatMap((z) => serien.map((s) => z.werte[s.key]))) * 1.1;
    const x = (v) => links + (v / max) * (breite - links - rechts);
    const svg = svgEl('svg', { viewBox: '0 0 ' + breite + ' ' + hoehe, role: 'presentation' });
    // Gitterlinien alle 5 (schmal: 10) Prozentpunkte, Achse bei 0.
    const tick = breite < 480 ? 0.1 : 0.05;
    for (let t = 0; t <= max + 1e-9; t = Math.round((t + tick) * 100) / 100) {
      svg.appendChild(svgEl('line', { x1: x(t), x2: x(t), y1: 0, y2: hoehe - 20, class: t === 0 ? 'achse' : 'gitter' }));
      svg.appendChild(svgEl('text', { x: x(t), y: hoehe - 4, 'text-anchor': 'middle' }, dez(t * 100, 0) + ' %'));
    }
    let y = 4;
    zeilen.forEach((z) => {
      const mitte = y + (serien.length * (balken + luecke)) / 2;
      svg.appendChild(svgEl('text', { x: links - 10, y: mitte + 4, 'text-anchor': 'end', class: 'kat' }, z.name));
      serien.forEach((s) => {
        const v = z.werte[s.key];
        // Balken mit runden Enden nur auf der Wertseite: Pfad statt rect waere genauer,
        // ein rect mit rx genuegt hier, weil der Balken an der Achse beginnt.
        const r = svgEl('rect', { x: x(0), y: y, width: Math.max(x(v) - x(0), 2), height: balken, rx: 3, fill: s.farbe, class: 'balken' });
        mitTip(r, prozent(v), z.name + ', ' + s.name);
        svg.appendChild(r);
        svg.appendChild(svgEl('text', { x: x(v) + 6, y: y + balken - 3, class: 'wertlabel' }, prozent(v)));
        y += balken + luecke;
      });
      y += gruppenAbstand;
    });
    ziel.appendChild(svg);
  }

  function tabelle(id, kopf, zeilen, zahlSpalten) {
    const t = document.getElementById(id);
    t.replaceChildren();
    const thead = el('thead'), tr = el('tr');
    kopf.forEach((h, i) => { const th = el('th', zahlSpalten.includes(i) ? 'zahl' : null, h); th.scope = 'col'; tr.appendChild(th); });
    thead.appendChild(tr);
    const tbody = el('tbody');
    zeilen.forEach((z) => {
      const r = el('tr');
      z.forEach((c, i) => {
        if (c instanceof Node) { const td = el('td'); td.appendChild(c); r.appendChild(td); }
        else r.appendChild(el('td', zahlSpalten.includes(i) ? 'zahl' : null, c));
      });
      tbody.appendChild(r);
    });
    t.append(thead, tbody);
  }

  // Effektstaerke r verbal einordnen (Cohen: ab 0,1 klein, ab 0,3 mittel, ab 0,5 gross).
  function effektWort(r) {
    const a = Math.abs(r);
    if (a < 0.1) return 'sehr klein';
    if (a < 0.3) return 'klein';
    if (a < 0.5) return 'mittel';
    return 'gross';
  }

  // Schluss zu H2/H3 aus dem 95 %-Konfidenzintervall der Wechselwirkung ableiten.
  function schlussText(r) {
    const nullDrin = r.ci95_unten <= 0 && r.ci95_oben >= 0;
    if (r.hypothese === 'H2') {
      return nullDrin ? 'nicht gestützt: Bus und Bahn reagieren gleich' : (r.interaktion_min > 0 ? 'gestützt: Bus stärker' : 'Gegenteil: Bahn stärker');
    }
    return nullDrin ? 'nicht gestützt: kein Unterschied' : (r.interaktion_min > 0 ? 'gestützt: HVZ stärker' : 'Gegenteil: ausserhalb HVZ stärker');
  }

  function zeigeVergleich(variante) {
    const tests = D.hypothesen.tests.filter((t) => t.variante === variante);
    const reg = D.hypothesen.regression.filter((t) => t.variante === variante);
    const finde = (name) => tests.find((t) => t.vergleich === name);
    const zeilen = GRUPPEN.map(([key, name]) => {
      const t = finde(key);
      return { name: name, werte: { sonst: t.verspaetet_sonst_anteil, stark: t.verspaetet_wetter_anteil } };
    });
    balkenGruppiert(document.getElementById('chart-vergleich'), zeilen, [
      { key: 'sonst', name: 'ohne starken Niederschlag', farbe: 'var(--serie1)' },
      { key: 'stark', name: 'bei starkem Niederschlag', farbe: 'var(--serie2)' },
    ]);
    tabelle('tab-vergleich',
      ['Gruppe', 'Halte mit starkem Niederschlag', 'Verspätet ohne', 'Verspätet mit', 'Mehr Verspätung im Mittel', 'Effektstärke r', 'p-Wert'],
      GRUPPEN.map(([key, name]) => {
        const t = finde(key);
        return [name, ganz(t.n_wetter), prozent(t.verspaetet_sonst_anteil), prozent(t.verspaetet_wetter_anteil),
          '+' + dez(t.differenz_min * 60, 0) + ' Sek.', dez(t.rang_biserial, 3) + ' (' + effektWort(t.rang_biserial) + ')', pwert(t.p_wert)];
      }), [1, 2, 3, 4, 5, 6]);
    tabelle('tab-regression',
      ['Hypothese', 'Unterschied des Regeneffekts', '95 %-Konfidenzintervall', 'p-Wert', 'Ergebnis'],
      reg.map((r) => {
        const text = schlussText(r);
        return [r.hypothese + (r.hypothese === 'H2' ? ' Bus gegen Bahn' : ' HVZ gegen übrige Zeit'),
          dez(r.interaktion_min * 60, 1) + ' Sek.', dez(r.ci95_unten * 60, 1) + ' bis ' + dez(r.ci95_oben * 60, 1) + ' Sek.',
          pwert(r.p_wert), text];
      }), [1, 2, 3]);

    // Fazit: aus den Zahlen der gewaehlten Variante formuliert.
    const h1 = finde('H1: starker Niederschlag');
    const h2 = reg.find((r) => r.hypothese === 'H2');
    const h3 = reg.find((r) => r.hypothese === 'H3');
    const fazit = document.getElementById('fazit-vergleich');
    fazit.replaceChildren(
      el('p', null, 'H1 ' + (h1.p_wert < 0.05 && h1.differenz_min > 0 ? 'gestützt' : 'nicht gestützt') + ': Bei starkem Niederschlag sind Halte im Mittel ' + dez(h1.differenz_min * 60, 0) +
        ' Sekunden später, der Anteil verspäteter Halte steigt von ' + prozent(h1.verspaetet_sonst_anteil) + ' auf ' +
        prozent(h1.verspaetet_wetter_anteil) + '. Die Effektstärke ist ' + effektWort(h1.rang_biserial) + ' (r = ' + dez(h1.rang_biserial, 2) + ').'),
      el('p', null, 'H2 (Bus stärker als Bahn) ' + schlussText(h2) + ' (Unterschied ' + dez(h2.interaktion_min * 60, 1) + ' Sek.).'),
      el('p', null, 'H3 (stärker in der Hauptverkehrszeit) ' + schlussText(h3) + ' (Unterschied ' + dez(h3.interaktion_min * 60, 1) + ' Sek.).'),
      el('p', 'klein-text', robust() ? 'Mit nur den Linien mit genug Messdaten bleiben alle drei Schlüsse gleich. Die Datenlücken verzerren das Ergebnis also nicht.' : 'Achtung: Mit nur den Linien mit genug Messdaten ändert sich mindestens ein Schluss.')
    );
  }

  // Sind die Schluesse mit und ohne Filter gleich (gleiche Richtung, gleiche Signifikanz)?
  function robust() {
    const a = D.hypothesen.regression.filter((r) => r.variante === 'alle Linien');
    const b = D.hypothesen.regression.filter((r) => r.variante !== 'alle Linien');
    const schluss = (r) => (r.ci95_unten <= 0 && r.ci95_oben >= 0) ? 0 : Math.sign(r.interaktion_min);
    return a.every((r) => schluss(r) === schluss(b.find((x) => x.hypothese === r.hypothese)));
  }

  let variante = 'alle Linien';
  segment(document.querySelector('#vergleich .segment'), 'variante', (v) => { variante = v; zeigeVergleich(v); });
  zeigeVergleich(variante);
  // Diagramme bei geaenderter Fensterbreite neu zeichnen (Breite wird aus dem Container gelesen).
  let warte;
  window.addEventListener('resize', () => {
    clearTimeout(warte);
    warte = setTimeout(() => {
      zeigeVergleich(variante);
      histogramm(document.getElementById('chart-q-bahn'), 'Bahn');
      histogramm(document.getElementById('chart-q-bus'), 'Bus');
    }, 150);
  });

  /* =========================================================
   * 3. Datenqualitaet (H4): Verteilung des Messanteils pro Linie
   * ========================================================= */

  function histogramm(ziel, gruppe) {
    const bins = Array.from({ length: 10 }, (_, i) => {
      const b = D.qualitaet.bins.find((x) => x.gruppe === gruppe && x.bin === i);
      return { bin: i, linien: b ? b.linien : 0, halte: b ? b.halte : 0 };
    });
    const breite = Math.max(ziel.clientWidth || 420, 260), hoehe = 200, links = 30, unten = 34, oben = 18;
    const max = Math.max(...bins.map((b) => b.linien));
    const bw = (breite - links) / 10;
    const y = (v) => oben + (1 - v / max) * (hoehe - unten - oben);
    const svg = svgEl('svg', { viewBox: '0 0 ' + breite + ' ' + hoehe, role: 'presentation' });
    // Horizontale Gitterlinien mit Achsenbeschriftung (Anzahl Linien).
    const schritt = max > 100 ? 50 : (max > 40 ? 20 : 10);
    for (let t = 0; t <= max; t += schritt) {
      svg.appendChild(svgEl('line', { x1: links, x2: breite, y1: y(t), y2: y(t), class: t === 0 ? 'achse' : 'gitter' }));
      svg.appendChild(svgEl('text', { x: links - 6, y: y(t) + 4, 'text-anchor': 'end' }, String(t)));
    }
    bins.forEach((b) => {
      const x0 = links + b.bin * bw + 1;
      const h = Math.max(y(0) - y(b.linien), b.linien ? 2 : 0);
      const r = svgEl('rect', { x: x0, y: y(0) - h, width: bw - 2, height: h, rx: 3, fill: 'var(--serie1)', class: 'balken' });
      mitTip(r, b.linien + ' Linien', (b.bin * 10) + '–' + (b.bin * 10 + 10) + ' % gemessen, ' + ganz(b.halte) + ' geplante Halte');
      svg.appendChild(r);
      if (b.linien) svg.appendChild(svgEl('text', { x: x0 + bw / 2 - 1, y: y(0) - h - 4, 'text-anchor': 'middle', class: 'wertlabel' }, String(b.linien)));
      if (b.bin % 2 === 0) svg.appendChild(svgEl('text', { x: x0 - 1, y: hoehe - unten + 16, 'text-anchor': 'middle' }, (b.bin * 10) + ' %'));
    });
    svg.appendChild(svgEl('text', { x: breite - 1, y: hoehe - unten + 16, 'text-anchor': 'end' }, '100 %'));
    svg.appendChild(svgEl('text', { x: (links + breite) / 2, y: hoehe - 2, 'text-anchor': 'middle' }, 'Anteil gemessener Ankünfte pro Linie'));
    // Schwelle 80 % als gestrichelte Linie mit Beschriftung.
    const xs = links + 8 * bw;
    svg.appendChild(svgEl('line', { x1: xs, x2: xs, y1: oben - 10, y2: y(0), class: 'schwelle' }));
    svg.appendChild(svgEl('text', { x: xs - 4, y: oben - 2, 'text-anchor': 'end', class: 'wertlabel' }, 'Schwelle 80 %'));
    ziel.replaceChildren(svg);
  }
  histogramm(document.getElementById('chart-q-bahn'), 'Bahn');
  histogramm(document.getElementById('chart-q-bus'), 'Bus');

  (function fazitQualitaet() {
    const s = (sch, g) => D.qualitaet.schwellen.find((x) => x.schwelle === sch && x.gruppe === g);
    const bahn = s(0.8, 'Bahn'), bus = s(0.8, 'Bus'), bus50 = s(0.5, 'Bus'), bus90 = s(0.9, 'Bus');
    document.getElementById('fazit-qualitaet').replaceChildren(
      el('p', null, 'Bei der Schwelle von 80 % bleiben ' + bahn.linien_vergleichbar + ' von ' + bahn.linien + ' Bahnlinien, aber nur ' +
        bus.linien_vergleichbar + ' von ' + bus.linien + ' Buslinien (' + prozent(bus.halte_anteil_vergleichbar, 0) + ' der Bus-Halte) vergleichbar.'),
      el('p', null, 'Die Schwelle selbst ist kaum entscheidend: Bei 50 % wären es ' + bus50.linien_vergleichbar + ', bei 90 % ' +
        bus90.linien_vergleichbar + ' Buslinien. Eine Linie wird entweder fast vollständig oder fast gar nicht gemessen, und das hängt am Betreiber.'),
      el('p', 'klein-text', 'Entscheid für den Lifecycle: In der Transformation werden nur gemessene Ankünfte verwendet, und das Dashboard markiert Linien unter 80 % deutlich. Geschätzte Zeiten werden nicht als Verspätung gezählt.')
    );
  })();

  (function betreiberTabelle() {
    tabelle('tab-betreiber', ['Betreiber', 'Verkehrsmittel', 'Geplante Ankünfte', 'Gemessen', 'Geschätzt', 'Status'],
      D.qualitaet.betreiber.map((b) => [b.betreiber, b.gruppe, ganz(b.halte_geplant), prozent(b.real_anteil), prozent(b.geschaetzt_anteil),
        statusBadge({ real_anteil: b.real_anteil, vergleichbar: b.real_anteil >= D.meta.schwelle_vergleichbar })]), [2, 3, 4]);
  })();

  /* =========================================================
   * 4. Data Lifecycle mit gemessenen Zahlen
   * ========================================================= */

  const PHASEN = [
    { name: 'Generation', zahl: mio(L.ist_zeilen_roh) + ' Zeilen',
      was: 'Fahrzeuge aller Verkehrsmittel der Schweiz melden Ankunftszeiten an die Open-Data-Plattform; MeteoSchweiz misst an ' + L.wetterstationen + ' Stationen in der Region.',
      technik: 'Ist-Daten v2 (CSV pro Tag), SwissMetNet (CSV)',
      heute: 'Archiv, 90 Tage (1.1. bis 31.3.2026)',
      ziel: 'Ist-Daten des Vortags täglich, Wetterprognose stündlich' },
    { name: 'Ingestion', zahl: ganz(L.ist_tage) + ' Tage geladen',
      was: 'Tagesdateien streamend lesen, auf Ostschweiz und Bahn/Bus filtern, pro Tag idempotent ersetzen, jeden Lauf im ingest_log protokollieren.',
      technik: 'Python, DuckDB read_csv',
      heute: 'manuell gestartet; ' + dez(L.ist_dauer_min, 0) + ' Min. Verarbeitung für 90 Tage (ohne Download)',
      ziel: 'täglicher Lauf (cron) für den Vortag' },
    { name: 'Storage', zahl: mio(L.halte) + ' Halte',
      was: 'Rohdaten als Parquet nach Betriebstag, Analyse in DuckDB (spaltenorientiert, eine Datei, kein Server).',
      technik: 'Parquet (305 MB), DuckDB (' + dez(L.duckdb_gb, 1) + ' GB)',
      heute: 'Historie bleibt unverändert, neue Tage kommen hinzu',
      ziel: 'Linien-Dokumente zusätzlich in MongoDB (Vergleich)' },
    { name: 'Transformation', zahl: mio(L.analyse_halte) + ' Halte',
      was: 'Nur gemessene, plausible Ankünfte; Zuordnung zur Wetterstation nach Distanz und Höhe; Wetter pro Stunde; Messanteil pro Linie (H4).',
      technik: 'SQL in DuckDB, Python (pandas, SciPy, statsmodels)',
      heute: 'nach jedem Ladevorgang neu',
      ziel: 'täglich nach der Ingestion' },
    { name: 'Serving', zahl: L.linien_dashboard + ' Linien',
      was: 'Dieses Dashboard: ein vorberechnetes JSON-Dokument pro Linie. Keine Rohdaten im Browser.',
      technik: 'statische Webseite, JSON (' + ganz(JSON.stringify(D).length / 1024) + ' KB)',
      heute: 'Stand des Exports',
      ziel: 'täglich neu, mit Wetterprognose für heute' },
  ];
  const phasenListe = document.getElementById('phasen');
  PHASEN.forEach((p) => {
    const li = el('li');
    li.append(el('h3', null, p.name), el('p', 'zahl-gross', p.zahl), el('p', null, p.was),
      el('p', 'label', 'Technik'), el('p', null, p.technik),
      el('p', 'label', 'Aktualität heute'), el('p', null, p.heute),
      el('p', 'label', 'Ziel finale Abgabe'), el('p', null, p.ziel));
    phasenListe.appendChild(li);
  });

  // Datenmenge pro Schritt auf logarithmischer Skala (sonst waeren die letzten Schritte unsichtbar).
  (function trichter() {
    const b = L.bereinigung;
    const schritte = [
      ['Rohdaten ganze Schweiz, alle Verkehrsmittel', L.ist_zeilen_roh],
      ['Ostschweiz, Bahn und Bus', L.ist_zeilen_gefiltert],
      ['gemessen und plausibel', b['7_behalten']],
      ['mit Wetterstation', L.analyse_halte],
      ['Stundenaggregat', L.analyse_stunde],
      ['Linien-Dokumente im Dashboard', L.linien_dashboard],
    ];
    const ziel = document.getElementById('trichter');
    const max = Math.log10(schritte[0][1]);
    schritte.forEach(([name, n]) => {
      const zeile = el('div', 'schritt');
      const bar = el('div', 'bar');
      bar.style.width = (Math.log10(n) / max * 100) + '%';
      mitTip(bar, ganz(n), name);
      zeile.append(el('span', null, name), bar, el('span', 'zahl', ganz(n)));
      ziel.appendChild(zeile);
    });
    ziel.appendChild(el('p', 'klein-text', 'Balkenlänge logarithmisch. Herausgefiltert wurden unter anderem ' +
      ganz(b['2_nicht_gemessen']) + ' nicht gemessene und ' + ganz(b['1_ankunft_fehlt']) + ' Halte ohne Ankunftszeit.'));
  })();

  tabelle('tab-unter', ['Unterströmung', 'Heute umgesetzt', 'Nächster Schritt'], [
    ['Security', 'Nur öffentliche Open Data ohne Personendaten; keine Schlüssel im Repo.', 'API-Schlüssel für Echtzeitdaten nur als Umgebungsvariable.'],
    ['Data Management', 'Quellenprofile, Datenmodell, Messanteil pro Linie und Betreiber (H4).', 'Prüfungen im ingest_log (Zeilen pro Tag, Messanteil) mit Warnung.'],
    ['DataOps', 'Idempotente Ingestion, ingest_log, Tests für Paket C.', 'Tests für Export und Dashboard-Daten.'],
    ['Data Architecture', 'Batch: Parquet und DuckDB für Analyse, kleines Aggregat für das Dashboard.', 'Täglicher Batch plus stündliche Wetterprognose.'],
    ['Orchestration', 'Feste Reihenfolge der Skripte, manuell gestartet.', 'Täglicher Zeitplan (cron oder GitHub Actions).'],
    ['Software Engineering', 'Git mit Pull Requests, kommentierter Code, Quellen nach APA 7.', 'Abgabe-Branch eingefroren, README mit beiden Wegen.'],
  ], []);

  tabelle('tab-speicher', ['Kriterium', 'Analyse: DuckDB auf Parquet', 'Dashboard heute: JSON-Dokumente', 'MongoDB (Vergleich Januar)'], [
    ['Abfragemuster', 'Aggregationen über Millionen Zeilen', 'ein Dokument pro Linie abrufen', 'Abruf pro Schlüssel, Aggregation möglich'],
    ['Antwortzeit Dashboard', 'gut für Auswertungen, nicht für direkten Zugriff vieler Nutzer', 'sofort (Datei im Browser)', 'wird gemessen'],
    ['Gleichzeitige Zugriffe', 'ein schreibender Prozess', 'beliebig (statische Datei)', 'viele Leser und Schreiber'],
    ['Aktualisierung', 'Batch, ganzer Tag ersetzen', 'Datei neu erzeugen', 'einzelne Dokumente ändern (stündliche Prognose)'],
    ['Datenstruktur', 'Tabellen, festes Schema', 'verschachtelt pro Linie', 'verschachtelt, Schema flexibel (Echtzeit-Feeds)'],
    ['Betrieb und Kosten', 'keine (eine Datei)', 'keine (statisches Hosting)', 'Server oder Cloud-Dienst'],
  ], []);
})();
