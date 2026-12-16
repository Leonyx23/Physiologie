(function () {
'use strict';
var D = JSON.parse(document.getElementById('data').textContent);
var app = document.getElementById('app');

/* ---------- Speicher (geht auch ohne localStorage) ---------- */
var mem = {};
var store = {
  get: function (k, d) {
    try { var v = localStorage.getItem('physiologie.' + k); if (v != null) return JSON.parse(v); } catch (e) {}
    return k in mem ? mem[k] : d;
  },
  set: function (k, v) {
    mem[k] = v;
    try { localStorage.setItem('physiologie.' + k, JSON.stringify(v)); } catch (e) {}
  }
};

/* ---------- Daten aufbereiten ---------- */
var THEMA = {}, SET = {}, FRAGE = {};
D.themen.forEach(function (t) { THEMA[t.id] = t; t.fragen = []; });
D.fragensets.forEach(function (s) {
  SET[s.id] = s;
  s.fragen.forEach(function (f, i) { f.set = s.id; f.nr = f.nr || String(i + 1); FRAGE[f.id] = f; if (THEMA[f.thema]) THEMA[f.thema].fragen.push(f); });
});

/* ---------- DOM-Helfer ---------- */
function el(tag, attrs) {
  var n = document.createElement(tag);
  if (attrs) for (var k in attrs) {
    var v = attrs[k];
    if (v == null || v === false) continue;
    if (k === 'text') n.textContent = v;
    else if (k === 'on') for (var ev in v) n.addEventListener(ev, v[ev]);
    else n.setAttribute(k, v === true ? '' : v);
  }
  for (var i = 2; i < arguments.length; i++) add(n, arguments[i]);
  return n;
}
function add(n, c) {
  if (c == null || c === false) return;
  if (Array.isArray(c)) c.forEach(function (x) { add(n, x); });
  else n.appendChild(typeof c === 'string' ? document.createTextNode(c) : c);
}
/* **fett** -> <b>, alles andere bleibt Text */
function rich(s) {
  var f = document.createDocumentFragment(), parts = String(s).split(/\*\*(.+?)\*\*/);
  parts.forEach(function (p, i) { if (p) f.appendChild(i % 2 ? el('b', { text: p }) : document.createTextNode(p)); });
  return f;
}
function plural(n, a, b) { return n + ' ' + (n === 1 ? a : b); }
/* Stand einer Frage: zählt das letzte Ergebnis (alte Einträge ohne „zuletzt“: einmal gewusst) */
function gewusst(s) { return !!s && (s.zuletzt != null ? s.zuletzt : s.ok > 0); }

/* ---------- Lernformat ---------- */
function quelle(q) {
  return el('p', { class: 'quelle' }, 'Quelle: ' + q.map(function (x) {
    var s = D.quellen[x[0]];
    return (s ? s.t : x[0]) + ', S. ' + x[1];
  }).join('; '));
}
function liste(items) {
  return el('ul', null, items.map(function (p) {
    if (Array.isArray(p)) return el('li', null, rich(p[0]), el('ul', null, p.slice(1).map(function (u) { return el('li', null, rich(u)); })));
    return el('li', null, rich(p));
  }));
}
function tabelle(t, breit) {
  var head = t[0];
  return el('div', { class: 'tbl-wrap' + (breit ? ' breit' : '') },
    el('table', null,
      el('thead', null, el('tr', null, head.map(function (h) { return el('th', null, rich(h)); }))),
      el('tbody', null, t.slice(1).map(function (r) {
        return el('tr', null, r.map(function (c, i) { return el('td', { 'data-label': head[i] }, rich(c)); }));
      }))));
}
function kette(fl) {
  var s = fl.s, chips = s.every(function (x) { return !x[1]; });
  var box = el('div', { class: 'fl' + (fl.loop ? ' loop' : '') + (chips ? ' chips' : '') });
  s.forEach(function (x, i) {
    if (i) box.appendChild(el('div', { class: 'fl-a', 'aria-hidden': 'true' }, s[i - 1][2] ? el('span', { text: s[i - 1][2] }) : null));
    box.appendChild(el('div', { class: 'fl-s' }, el('div', { class: 'fl-t' }, rich(x[0])), x[1] ? el('div', { class: 'fl-u' }, rich(x[1])) : null));
  });
  if (fl.loop) box.appendChild(el('div', { class: 'fl-loop', text: '↺ wieder von vorn: ' + s[0][0].replace(/\*\*/g, '') }));
  return el('figure', null, box, fl.c ? el('figcaption', null, rich(fl.c)) : null);
}
function balken(br) {
  var max = Math.max.apply(null, br.s.map(function (x) { return x[1]; })) || 1;
  return el('figure', null, el('div', { class: 'br' }, br.s.map(function (x) {
    return el('div', { class: 'br-r' },
      el('div', { class: 'br-l' }, rich(x[0])),
      el('div', { class: 'br-t' }, el('div', { class: 'br-f', style: 'width:' + Math.max(2, x[1] / max * 100).toFixed(1) + '%' })),
      el('div', { class: 'br-v' }, rich(x[2])));
  })), br.c ? el('figcaption', null, rich(br.c)) : null);
}
function schichten(ly) {
  return el('figure', null, el('div', { class: 'ly' },
    ly.top ? el('div', { class: 'ly-e', text: ly.top }) : null,
    ly.s.map(function (x, i) {
      return el('div', { class: 'ly-s', style: '--i:' + i + ';--n:' + ly.s.length },
        el('span', { class: 'ly-n' }, rich(x[0])), x[1] ? el('span', { class: 'ly-x' }, rich(x[1])) : null);
    }),
    ly.bot ? el('div', { class: 'ly-e', text: ly.bot }) : null), ly.c ? el('figcaption', null, rich(ly.c)) : null);
}
function merke(m) {
  return el('div', { class: 'merke' }, el('div', { class: 'merke-k', text: 'Merke' }),
    Array.isArray(m) ? liste(m) : el('p', null, rich(m)));
}
function bild(b) {
  var fig = el('figure', { class: 'bild' });
  var svg = D.bilder && D.bilder[b.n];
  if (svg) {
    var doc = new DOMParser().parseFromString(svg, 'image/svg+xml');
    if (doc.documentElement.nodeName === 'svg') {
      var node = document.importNode(doc.documentElement, true);
      node.setAttribute('role', 'img');
      node.setAttribute('aria-label', b.u.replace(/\*\*/g, ''));
      fig.appendChild(node);
      if (D.animationen && D.animationen[b.n]) fig.appendChild(ablauf(node, b.n, D.animationen[b.n]));
    }
  }
  fig.appendChild(el('figcaption', null, rich(b.u)));
  return fig;
}

/* ---------- Abläufe: startbare Animation eines Schaubilds (Daten: inhalt/animationen.py) ----------
   Jeder Schritt setzt den Zielzustand (sichtbar, Versatz, Größe); CSS-Übergänge blenden weich dorthin,
   deshalb geht es vor und zurück gleich. Ohne Start bleibt das Bild vollständig wie gezeichnet. */
var RUHIG = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
function ablauf(svg, name, A) {
  var S = A.schritte, nur = A.nur || [], k = -1, uhr = null, raf = null, punkte = null;
  function q(id) { return svg.querySelector('[id="' + name + '-' + id + '"]'); }
  var alle = {}, spaeter = {};
  nur.forEach(function (i) { alle[i] = 1; spaeter[i] = 1; });
  S.forEach(function (s) {
    (s.an || []).forEach(function (i) { alle[i] = 1; spaeter[i] = 1; });
    (s.aus || []).concat(s.puls || [], Object.keys(s.bew || {}), Object.keys(s.gr || {})).forEach(function (i) { alle[i] = 1; });
  });
  Object.keys(alle).forEach(function (i) {
    var e = q(i); if (!e) return;
    e.classList.add('anim-el');
    var u = A.ursprung && A.ursprung[i];
    if (u) { e.style.transformBox = 'view-box'; e.style.transformOrigin = u[0] + 'px ' + u[1] + 'px'; }
  });
  function zustand(n) {
    var z = { sicht: {}, bew: {}, gr: {} };
    if (n < 0) { nur.forEach(function (i) { z.sicht[i] = false; }); return z; }
    Object.keys(spaeter).forEach(function (i) { z.sicht[i] = false; });
    for (var j = 0; j <= n; j++) {
      var s = S[j];
      (s.an || []).forEach(function (i) { z.sicht[i] = true; });
      (s.aus || []).forEach(function (i) { z.sicht[i] = false; });
      for (var b in s.bew || {}) z.bew[b] = s.bew[b];
      for (var g in s.gr || {}) z.gr[g] = s.gr[g];
    }
    return z;
  }
  function zeichne() {
    var z = zustand(k), s = S[k] || {};
    Object.keys(alle).forEach(function (i) {
      var e = q(i); if (!e) return;
      e.style.opacity = z.sicht[i] === false ? '0' : '';
      var t = '', b = z.bew[i], g = z.gr[i];
      if (b && (b[0] || b[1])) t += 'translate(' + b[0] + 'px,' + b[1] + 'px) ';
      if (g != null && g !== 1) t += 'scale(' + (Array.isArray(g) ? g.join(',') : g) + ')';
      e.style.transform = t;
      e.classList.toggle('anim-puls', (s.puls || []).indexOf(i) >= 0);
    });
    fluss(s.fluss || []);
  }
  /* Teilchen, die einen (unsichtbaren) Pfad entlanglaufen, solange der Schritt steht */
  function fluss(f) {
    if (raf) cancelAnimationFrame(raf);
    raf = null;
    if (punkte) punkte.remove();
    punkte = null;
    if (!f.length) return;
    punkte = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    var spur = [];
    f.forEach(function (x) {
      var p = q(x[0]); if (!p || !p.getTotalLength) return;
      var len = p.getTotalLength();
      for (var i = 0; i < x[2]; i++) {
        var c = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
        c.setAttribute('r', '4.5'); c.setAttribute('class', x[1]);
        punkte.appendChild(c);
        spur.push({ c: c, p: p, len: len, off: i / x[2] });
      }
    });
    svg.appendChild(punkte);
    var t0 = performance.now();
    function lauf(t) {
      spur.forEach(function (o) {
        var a = RUHIG ? o.off : (o.off + (t - t0) / 2600) % 1, pt = o.p.getPointAtLength(a * o.len);
        o.c.setAttribute('cx', pt.x.toFixed(1)); o.c.setAttribute('cy', pt.y.toFixed(1));
        /* weich ein- und ausblenden an den Pfadenden */
        o.c.style.opacity = Math.min(1, a * 8, (1 - a) * 8).toFixed(2);
      });
      if (!RUHIG) raf = requestAnimationFrame(lauf);
    }
    lauf(t0);
  }
  var box = el('div', { class: 'ablauf' });
  var text = el('p', { class: 'ab-text', 'aria-live': 'polite' });
  var start = el('button', { type: 'button', class: 'ab-start', on: { click: function () { geh(0, true); } } }, '▶ Ablauf zeigen');
  var zur = el('button', { type: 'button', 'aria-label': 'Schritt zurück', on: { click: function () { halt(); geh(k - 1); } } }, '◀');
  var spiel = el('button', { type: 'button', class: 'ab-spiel', on: { click: function () {
    if (uhr) halt(); else if (k >= S.length - 1) geh(0, true); else { geh(k + 1, true); }
  } } });
  var vor = el('button', { type: 'button', 'aria-label': 'Schritt vor', on: { click: function () { halt(); geh(k + 1); } } }, '▶');
  var ende = el('button', { type: 'button', 'aria-label': 'Ablauf beenden', on: { click: function () { halt(); geh(-1); } } }, '✕');
  var stand = el('span', { class: 'ab-stand' });
  var leiste = el('div', { class: 'ab-knoepfe' }, zur, spiel, vor, stand, ende);
  function halt() { clearTimeout(uhr); uhr = null; knopf(); }
  function knopf() { spiel.textContent = uhr ? '⏸ Pause' : (k >= S.length - 1 ? '↺ Nochmal' : '▶ Weiter'); }
  function geh(n, auto) {
    clearTimeout(uhr); uhr = null;
    k = Math.max(-1, Math.min(S.length - 1, n));
    box.classList.toggle('laeuft', k >= 0);
    zeichne();
    if (k < 0) { var weg = document.activeElement === ende; text.textContent = ''; if (weg) start.focus(); return; }
    text.textContent = '';
    text.appendChild(el('b', { text: 'Schritt ' + (k + 1) + ' von ' + S.length + ': ' }));
    text.appendChild(rich(S[k].t));
    stand.textContent = (k + 1) + '/' + S.length;
    zur.disabled = k === 0; vor.disabled = k === S.length - 1;
    /* Lesezeit: ruhig genug zum Mitlesen, längere Texte bekommen mehr Zeit */
    if (auto && k < S.length - 1) uhr = setTimeout(function () { geh(k + 1, true); }, Math.max(2800, 55 * S[k].t.length));
    knopf();
  }
  zeichne();
  box.appendChild(start); box.appendChild(text); box.appendChild(leiste);
  return box;
}
function abschnitt(a, tag) {
  var box = el('section', { class: 'abschnitt' });
  if (a.h) box.appendChild(el(tag || 'h2', null, rich(a.h)));
  if (a.bild) box.appendChild(bild(a.bild));
  if (a.li) box.appendChild(liste(a.li));
  if (a.tb) box.appendChild(tabelle(a.tb, true));
  if (a.tc) box.appendChild(tabelle(a.tc, false));
  if (a.fl) box.appendChild(kette(a.fl));
  if (a.br) box.appendChild(balken(a.br));
  if (a.ly) box.appendChild(schichten(a.ly));
  if (a.m) box.appendChild(merke(a.m));
  if (a.q) box.appendChild(quelle(a.q));
  return box;
}
function abbildung(f, wieBei) {
  if (!f.abb) return null;
  var inhalt = f.abb.map(function (a) { return abschnitt(a, 'h3'); });
  if (wieBei) return el('details', { class: 'frage-abb' }, el('summary', { text: 'Abbildung wie bei ' + wieBei + ' – antippen zum Zeigen' }), inhalt);
  return el('div', { class: 'frage-abb' }, inhalt);
}
function antwort(f) {
  return el('div', { class: 'antwort' },
    f.a.map(function (a) { return abschnitt(a, 'h3'); }),
    f.korr ? el('div', { class: 'korr' }, el('div', { class: 'korr-k', text: '✎ Korrigiert und ergänzt' }), liste(f.korr)) : null,
    quelle(f.q));
}

/* ---------- Ansichten ---------- */
var TABS = [['lernen', 'Lernen'], ['razzia', 'Razzia'], ['abfragen', 'Abfragen'], ['suche', 'Suche'], ['neu', 'Neu']];
function shell(tab, view, inhalt) {
  var neuNeu = D.neu.length && store.get('neu') !== D.neu[0].id;
  app.textContent = '';
  app.appendChild(el('header', { class: 'top' },
    el('div', { class: 'brand' }, el('span', { class: 'logo', 'aria-hidden': 'true' }), 'Physiologie'),
    el('nav', { class: 'tabs' }, TABS.map(function (t) {
      return el('a', { href: '#/' + t[0], 'data-tab': t[0], 'aria-current': t[0] === tab ? 'page' : null },
        t[1], t[0] === 'neu' && neuNeu ? el('span', { class: 'dot', 'aria-label': 'neu' }) : null);
    }))));
  var main = el('main', { 'data-view': view }, inhalt);
  app.appendChild(main);
  return main;
}
function zurueck(href, text) { return el('a', { class: 'zurueck', href: href, text: '← ' + text }); }


function abteilungen(themen) {
  return D.abteilungen.map(function (a) {
    return [a, themen.filter(function (t) { return t.bereich === a.titel; })];
  }).filter(function (g) { return g[1].length; });
}

function vLernen() {
  shell('lernen', 'lernen', [
    el('h1', { text: 'Lernen' }),
    D.themen.length ? abteilungen(D.themen).map(function (g) {
      return el('section', { class: 'gruppe abteilung', 'data-abteilung': g[0].id }, el('h2', { text: g[0].titel }),
        g[0].kurz ? el('p', { class: 'meta', text: g[0].kurz }) : null,
        el('div', { class: 'karten' }, g[1].map(function (t) {
          return el('a', { class: 'karte-l thema-link', href: '#/lernen/' + t.id, 'data-thema': t.id },
            el('span', { class: 'k-t', text: t.titel }),
            t.kurz ? el('span', { class: 'k-k', text: t.kurz }) : null,
            t.fragen.length ? el('span', { class: 'k-m', text: plural(t.fragen.length, 'Razzia-Frage', 'Razzia-Fragen') }) : null);
        })));
    }) : el('p', { class: 'leer', text: 'Noch keine Themen.' })
  ]);
}

function vThema(t) {
  var secs = t.lern.map(function (a) { return abschnitt(a); });
  var heads = t.lern.map(function (a, i) { return [a.h, secs[i]]; }).filter(function (x) { return x[0]; });
  shell('lernen', 'thema', [
    zurueck('#/lernen', 'Alle Themen'),
    el('h1', { text: t.titel }),
    el('p', { class: 'meta', text: 'Abteilung ' + t.bereich }),
    heads.length > 2 ? el('nav', { class: 'inhalt', 'aria-label': 'Inhalt' }, heads.map(function (x) {
      return el('button', { type: 'button', on: { click: function () { x[1].scrollIntoView({ behavior: 'smooth', block: 'start' }); } } },
        x[0].replace(/\*\*/g, ''));
    })) : null,
    secs,
    t.fragen.length ? el('div', { class: 'thema-fragen' },
      el('a', { href: '#/razzia/thema/' + t.id, text: 'Razzia-Fragen zu diesem Thema (' + t.fragen.length + ') →' })) : null
  ]);
}

function fragenListe(fragen, offenId) {
  var stand = store.get('stand', {}), vorAbb = null, vorNr = null;
  return el('div', { class: 'fragen' }, fragen.map(function (f) {
    var abbKey = f.abb ? JSON.stringify(f.abb) : null, wieBei = abbKey && abbKey === vorAbb ? vorNr : null;
    if (abbKey && !wieBei) { vorAbb = abbKey; vorNr = f.nr; }
    if (!abbKey) vorAbb = null;
    var s = stand[f.id], th = THEMA[f.thema];
    var box = el('div', { class: 'frage' + (f.id === offenId ? ' offen' : ''), 'data-id': f.id });
    box.appendChild(el('button', { type: 'button', class: 'frage-f', 'aria-expanded': f.id === offenId ? 'true' : 'false',
      on: { click: function () { var o = box.classList.toggle('offen'); this.setAttribute('aria-expanded', o); alleText(); } } },
      el('span', { class: 'nr', text: f.nr }), el('span', { class: 'ft' }, rich(f.f)),
      s ? el('span', { class: 'st' + (gewusst(s) ? ' ok' : ''), title: gewusst(s) ? 'zuletzt gewusst' : 'noch üben', text: gewusst(s) ? '✓' : '•' }) : null));
    var ab = abbildung(f, wieBei);
    if (ab) box.appendChild(ab);
    box.appendChild(el('div', { class: 'frage-meta' },
      th ? el('a', { class: 'zum-thema', href: '#/lernen/' + th.id, text: th.titel }) : null,
      f.korr ? el('span', { class: 'korr-tag', text: '✎ korrigiert' }) : null));
    box.appendChild(antwort(f));
    return box;
  }));
}
function alleText() {
  var b = document.getElementById('alle');
  if (!b) return;
  var zu = document.querySelectorAll('.frage:not(.offen)').length;
  b.textContent = zu ? 'Alle aufdecken' : 'Alle verdecken';
}
function alleKnopf() {
  return el('button', { type: 'button', id: 'alle', class: 'knopf leise', on: { click: function () {
    var zu = document.querySelectorAll('.frage:not(.offen)').length > 0;
    document.querySelectorAll('.frage').forEach(function (f) { f.classList.toggle('offen', zu); f.querySelector('.frage-f').setAttribute('aria-expanded', zu); });
    alleText();
  } } }, 'Alle aufdecken');
}

function vRazzia() {
  var stand = store.get('stand', {});
  function anzahl(list) { return list.filter(function (f) { return gewusst(stand[f.id]); }).length; }
  var mitFragen = D.themen.filter(function (t) { return t.fragen.length; });
  shell('razzia', 'razzia', [
    el('h1', { text: 'Razzia' }),
    el('p', { class: 'meta', text: 'Die Fragensammlungen mit geprüften Antworten. Antippen zum Aufdecken – oder unter „Abfragen“ üben.' }),
    D.fragensets.length ? el('div', { class: 'karten' }, D.fragensets.map(function (s) {
      return el('a', { class: 'karte-l set-link', href: '#/razzia/' + s.id, 'data-set': s.id },
        el('span', { class: 'k-t', text: s.titel }),
        s.kurz ? el('span', { class: 'k-k', text: s.kurz }) : null,
        el('span', { class: 'k-m', text: plural(s.fragen.length, 'Frage', 'Fragen') + ' · ' + anzahl(s.fragen) + ' gewusst' }));
    })) : el('p', { class: 'leer', text: 'Noch keine Fragen.' }),
    mitFragen.length ? el('section', { class: 'gruppe' }, el('h2', { text: 'Nach Thema' }),
      abteilungen(mitFragen).map(function (g) {
        return el('div', null, el('h3', { text: g[0].titel }), el('div', { class: 'karten' }, g[1].map(function (t) {
          return el('a', { class: 'karte-l', href: '#/razzia/thema/' + t.id },
            el('span', { class: 'k-t', text: t.titel }),
            el('span', { class: 'k-m', text: plural(t.fragen.length, 'Frage', 'Fragen') + ' · ' + anzahl(t.fragen) + ' gewusst' }));
        })));
      })) : null
  ]);
}

function vSet(titel, sub, fragen, offenId, back) {
  shell('razzia', 'set', [
    zurueck(back || '#/razzia', 'Razzia'),
    el('h1', { text: titel }),
    el('p', { class: 'meta', text: sub }),
    el('div', { class: 'leiste' }, el('span', { class: 'hinweis', text: 'Frage antippen zum Aufdecken' }), alleKnopf()),
    fragenListe(fragen, offenId)
  ]);
  alleText();
  if (offenId) {
    var n = document.querySelector('.frage[data-id="' + offenId + '"]');
    if (n) setTimeout(function () { n.scrollIntoView({ block: 'start' }); }, 0);
  }
}

/* ---------- Abfragen ---------- */
var Q = null; /* laufende Abfrage */
function mischen(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
var wahl = null;
function vAbfragen() {
  if (Q && !Q.fertig) return vKarte();
  var gruppen = D.fragensets.map(function (s) {
    var ts = [];
    s.fragen.forEach(function (f) { if (ts.indexOf(f.thema) < 0) ts.push(f.thema); });
    return [s, ts.map(function (id) { return { key: s.id + '|' + id, titel: THEMA[id] ? THEMA[id].titel : id,
      fragen: s.fragen.filter(function (f) { return f.thema === id; }) }; })];
  });
  if (!wahl) { wahl = {}; gruppen.forEach(function (g) { g[1].forEach(function (x) { wahl[x.key] = true; }); }); }
  var nurUnsicher = { v: false };
  shell('abfragen', 'abfragen', [
    el('h1', { text: 'Abfragen' }),
    el('p', { class: 'meta', text: 'Wähle, was du üben willst. Die Fragen kommen gemischt. Was du nicht wusstest, kommt am Ende noch einmal.' }),
    gruppen.map(function (g) {
      return el('fieldset', { class: 'wahl' }, el('legend', { text: g[0].titel }), g[1].map(function (x) {
        return el('label', null, el('input', { type: 'checkbox', checked: !!wahl[x.key], on: { change: function () { wahl[x.key] = this.checked; } } }),
          el('span', { text: x.titel }), el('span', { class: 'anz', text: x.fragen.length }));
      }));
    }),
    el('label', { class: 'opt' }, el('input', { type: 'checkbox', on: { change: function () { nurUnsicher.v = this.checked; } } }),
      el('span', { text: 'Nur Fragen, die ich noch nicht gewusst habe' })),
    el('div', { class: 'meldung' }),
    el('button', { type: 'button', id: 'start', class: 'knopf', text: 'Los geht’s', on: { click: function () {
      var stand = store.get('stand', {});
      var fr = [];
      gruppen.forEach(function (g) { g[1].forEach(function (x) { if (wahl[x.key]) fr = fr.concat(x.fragen); }); });
      if (nurUnsicher.v) fr = fr.filter(function (f) { return !gewusst(stand[f.id]); });
      if (!fr.length) {
        var m = document.querySelector('.meldung');
        m.textContent = '';
        m.appendChild(el('p', { class: 'leer', text: nurUnsicher.v ? 'In dieser Auswahl hast du schon alles gewusst.' : 'Bitte mindestens ein Thema wählen.' }));
        return;
      }
      starte(fr);
    } } })
  ]);
}
function starte(fr) {
  Q = { reihe: mischen(fr.slice()), n: fr.length, erst: {}, gewusst: 0, fertig: false };
  vKarte();
}
function vKarte() {
  if (!Q.reihe.length) { Q.fertig = true; return vEnde(); }
  var f = Q.reihe[0], th = THEMA[f.thema];
  var done = Q.n - new Set(Q.reihe.map(function (x) { return x.id; })).size;
  var ant = antwort(f), knoepfe;
  function bewerte(ok) {
    var stand = store.get('stand', {}), s = stand[f.id] || { ok: 0, nochmal: 0 };
    if (ok) s.ok++; else s.nochmal++;
    s.zuletzt = ok;
    s.t = Date.now();
    stand[f.id] = s;
    store.set('stand', stand);
    if (!(f.id in Q.erst)) { Q.erst[f.id] = ok; if (ok) Q.gewusst++; }
    Q.reihe.shift();
    if (!ok) Q.reihe.push(f);
    vKarte();
    window.scrollTo(0, 0);
  }
  knoepfe = el('div', { class: 'k-knoepfe', hidden: true },
    el('button', { type: 'button', id: 'nochmal', class: 'knopf leise', text: 'Nochmal', on: { click: function () { bewerte(false); } } }),
    el('button', { type: 'button', id: 'gewusst', class: 'knopf', text: 'Gewusst', on: { click: function () { bewerte(true); } } }));
  var zeigen = el('button', { type: 'button', id: 'zeigen', class: 'knopf', text: 'Antwort zeigen', on: { click: function () {
    karte.classList.add('offen'); zeigen.hidden = true; knoepfe.hidden = false;
  } } });
  var karte = el('div', { class: 'karte' },
    el('div', { class: 'k-meta' }, el('span', { text: done + ' von ' + Q.n + ' geschafft' }), th ? el('span', { text: th.titel }) : null),
    el('div', { class: 'k-frage' }, rich(f.f)), abbildung(f), ant);
  shell('abfragen', 'karte', [
    el('div', { class: 'fortschritt' }, el('div', { style: 'width:' + (done / Q.n * 100).toFixed(1) + '%' })),
    karte, zeigen, knoepfe,
    el('button', { type: 'button', class: 'link', text: 'Abfrage beenden', on: { click: function () { Q = null; vAbfragen(); } } })
  ]);
}
function vEnde() {
  var falsch = Object.keys(Q.erst).filter(function (id) { return !Q.erst[id]; }).map(function (id) { return FRAGE[id]; });
  shell('abfragen', 'ende', [
    el('div', { class: 'ende' },
      el('h1', { text: 'Geschafft!' }),
      el('p', { class: 'gross', text: Q.gewusst + ' von ' + Q.n + ' beim ersten Mal gewusst' }),
      falsch.length ? el('div', null, el('h2', { text: 'Diese solltest du noch üben' }),
        el('ul', null, falsch.map(function (f) { return el('li', null, el('a', { href: '#/razzia/' + f.set + '/' + f.id }, rich(f.f))); }))) : null,
      el('div', { class: 'leiste' },
        falsch.length ? el('button', { type: 'button', class: 'knopf', text: 'Die ' + falsch.length + ' üben', on: { click: function () { starte(falsch); } } }) : null,
        el('button', { type: 'button', class: 'knopf leise', text: 'Neue Abfrage', on: { click: function () { Q = null; vAbfragen(); } } })))
  ]);
}

/* ---------- Suche ---------- */
function norm1(c) {
  var l = c.toLowerCase();
  if (l === 'ß') return 'ss';
  return l.normalize('NFKD').replace(/[̀-ͯ]/g, '');  /* NFKD: ₂ → 2, ² → 2 */
}
function normMap(s) { var out = '', map = []; for (var i = 0; i < s.length; i++) { var n = norm1(s[i]); for (var j = 0; j < n.length; j++) { out += n[j]; map.push(i); } } return { s: out, map: map }; }
function woerter(q) { return normMap(q).s.split(/[^a-z0-9α-ω]+/).filter(Boolean); }
function textVon(a) {
  var t = [];
  (function walk(x) { if (typeof x === 'string') t.push(x.replace(/\*\*/g, '')); else if (Array.isArray(x)) x.forEach(walk); else if (x && typeof x === 'object') for (var k in x) if (k !== 'q' && k !== 'loop' && k !== 'n') walk(x[k]); })(a);
  return t.join(' · ');
}
var INDEX = null;
function index() {
  if (INDEX) return INDEX;
  INDEX = [];
  D.themen.forEach(function (t) { var txt = t.titel + ' · ' + textVon(t.lern); INDEX.push({ art: 'Lernseite', titel: t.titel, href: '#/lernen/' + t.id, txt: txt, n: normMap(txt) }); });
  D.fragensets.forEach(function (s) { s.fragen.forEach(function (f) {
    var txt = f.f + ' · ' + textVon(f.abb || []) + ' · ' + textVon(f.a); INDEX.push({ art: s.titel + ', Frage ' + f.nr, titel: f.f.replace(/\*\*/g, ''), href: '#/razzia/' + s.id + '/' + f.id, txt: txt, n: normMap(txt) });
  }); });
  return INDEX;
}
var suchText = '';
function vSuche() {
  var res = el('div', { class: 'ergebnis' });
  var inp = el('input', { id: 'q', type: 'search', placeholder: 'z. B. Glykolyse, Laktat, Herzzeitvolumen', autocomplete: 'off', value: suchText });
  var tm;
  inp.addEventListener('input', function () { clearTimeout(tm); tm = setTimeout(function () { suchText = inp.value; zeige(); }, 120); });
  function zeige() {
    res.textContent = '';
    var w = woerter(suchText);
    if (!suchText.trim()) { res.appendChild(el('p', { class: 'hinweis', text: 'Durchsucht alle Lernseiten, Fragen und Antworten.' })); return; }
    if (!w.length) { res.appendChild(el('p', { class: 'leer', text: 'Bitte ein Wort mit Buchstaben oder Zahlen eingeben.' })); return; }
    var hits = index().filter(function (e) { return w.every(function (x) { return e.n.s.indexOf(x) >= 0; }); });
    if (!hits.length) { res.appendChild(el('p', { class: 'leer', text: 'Nichts gefunden.' })); return; }
    res.appendChild(el('p', { class: 'hinweis', text: plural(hits.length, 'Treffer', 'Treffer') }));
    hits.slice(0, 80).forEach(function (e) {
      var p = e.n.s.indexOf(w[0]), a = e.n.map[p], b = e.n.map[p + w[0].length - 1] + 1;
      var s0 = Math.max(0, a - 60), s1 = Math.min(e.txt.length, b + 80);
      res.appendChild(el('a', { class: 'treffer', href: e.href },
        el('span', { class: 'k-m', text: e.art }), el('span', { class: 'k-t', text: e.titel }),
        el('span', { class: 'snip' }, (s0 ? '…' : '') + e.txt.slice(s0, a), el('mark', { text: e.txt.slice(a, b) }), e.txt.slice(b, s1) + (s1 < e.txt.length ? '…' : ''))));
    });
  }
  shell('suche', 'suche', [el('h1', { text: 'Suche' }), inp, res]);
  zeige();
  inp.focus();
}

/* ---------- Neu ---------- */
function vNeu() {
  if (D.neu.length) store.set('neu', D.neu[0].id);
  shell('neu', 'neu', [el('h1', { text: 'Neu' }), D.neu.map(function (n) {
    return el('article', { class: 'neu-eintrag' }, el('p', { class: 'meta', text: n.datum }), el('h2', { text: n.titel }), liste(n.punkte));
  })]);
}

/* ---------- Router ---------- */
function route() {
  var h = location.hash.replace(/^#\/?/, '').split('/').map(function (x) { try { return decodeURIComponent(x); } catch (e) { return x; } });
  var top = h[0] || 'lernen';
  if (top !== 'abfragen' && Q && Q.fertig) Q = null;
  if (top === 'lernen' && !h[1]) return vLernen();
  if (top === 'lernen' && THEMA[h[1]]) return vThema(THEMA[h[1]]);
  if (top === 'razzia' && !h[1]) return vRazzia();
  if (top === 'razzia' && h[1] === 'thema' && THEMA[h[2]]) {
    var t = THEMA[h[2]];
    return vSet(t.titel, 'Razzia-Fragen aus allen Sammlungen zu diesem Thema', t.fragen, null, '#/razzia');
  }
  if (top === 'razzia' && SET[h[1]]) {
    var s = SET[h[1]];
    return vSet(s.titel, plural(s.fragen.length, 'Frage', 'Fragen'), s.fragen, FRAGE[h[2]] ? h[2] : null);
  }
  if (top === 'abfragen') return vAbfragen();
  if (top === 'suche') return vSuche();
  if (top === 'neu') return vNeu();
  location.replace('#/lernen');
}
window.addEventListener('hashchange', function () { route(); if (!/^#\/razzia\/[^/]+\/./.test(location.hash)) window.scrollTo(0, 0); });
route();
})();
