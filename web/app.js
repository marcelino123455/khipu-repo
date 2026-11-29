/* hack-quipu · demo web. JS sin frameworks ni dependencias.
 * Los datos del corpus se leen EN VIVO desde la fuente oficial (commit fijado) y no se guardan en el repo.
 * Solo web/data/resultados.json trae nuestros resultados derivados (ids, p-valores, descripciones).
 */
(function (root) {
  'use strict';

  /* ================= fuentes de datos ================= */
  var COMMIT = '00f56d77fd021ead55177dd046c34340638c2609';
  var BASE = 'https://raw.githubusercontent.com/open-quipu/quipus/' + COMMIT + '/medium/';
  var URLS = {
    cords: BASE + 'cords.csv',
    quipus: BASE + 'quipus.csv',
    hcords: 'https://hackatonquipu.com/recursos/huanuco/cords.csv',
    hgrupos: 'https://hackatonquipu.com/recursos/huanuco/model_group_spacing.csv'
  };

  /* ================= utilidades de formato ================= */
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function fmtInt(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); }
  function fmtNum(n, d) {
    if (n == null || isNaN(n)) return '—';
    if (d == null) d = Math.abs(n) >= 100 ? 0 : 2;
    var s = Number(n).toFixed(d);
    if (d > 0) s = s.replace(/0+$/, '').replace(/\.$/, '');
    var partes = s.split('.');
    partes[0] = partes[0].replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    return partes.join(',');
  }
  function fmtP(p) {
    if (p == null || isNaN(p)) return '—';
    if (p < 0.0001) return '< 0,0001';
    if (p < 0.001) return p.toFixed(4).replace('.', ',');
    if (p < 0.01) return String(+p.toFixed(4)).replace('.', ',');
    if (p < 0.1) return p.toFixed(3).replace('.', ',');
    return p.toFixed(2).replace('.', ',');
  }

  function pEq(p) { return (p != null && p < 0.0001) ? '< 0,0001' : '= ' + fmtP(p); }

  /* ================= CSV (RFC 4180, con BOM) ================= */
  function parseCSV(t) {
    if (t.charCodeAt(0) === 0xFEFF) t = t.slice(1);
    var filas = [], fila = [], i = 0, n = t.length;
    while (i < n) {
      var c = t.charCodeAt(i);
      if (c === 34) {
        var j = i + 1, campo = '';
        for (;;) {
          var k = t.indexOf('"', j);
          if (k === -1) { campo += t.slice(j); i = n; break; }
          campo += t.slice(j, k);
          if (t.charCodeAt(k + 1) === 34) { campo += '"'; j = k + 2; }
          else { i = k + 1; break; }
        }
        fila.push(campo);
      } else {
        var m = i;
        while (m < n) { var d0 = t.charCodeAt(m); if (d0 === 44 || d0 === 10 || d0 === 13) break; m++; }
        fila.push(t.slice(i, m));
        i = m;
      }
      var d = t.charCodeAt(i);
      if (d === 44) { i++; if (i >= n) { fila.push(''); filas.push(fila); fila = []; } }
      else { // fin de línea o de texto
        if (d === 13 && t.charCodeAt(i + 1) === 10) i++;
        i++;
        if (!(fila.length === 1 && fila[0] === '')) filas.push(fila);
        fila = [];
      }
    }
    if (fila.length && !(fila.length === 1 && fila[0] === '')) filas.push(fila);
    return filas;
  }
  function columnas(filas) {
    var ix = {};
    filas[0].forEach(function (h, i) { ix[h.trim()] = i; });
    return ix;
  }

  /* ================= colores Ascher (aproximados) ================= */
  var ASCHER = {
    W: ['#ffffff', 'blanco'], KB: ['#4a3223', 'marrón oscuro'], AB: ['#b08a5e', 'marrón claro'], MB: ['#7b5436', 'marrón medio'],
    DB: ['#3b2a1e', 'marrón muy oscuro'], LB: ['#c9ad82', 'marrón pálido'], CB: ['#a07a4b', 'marrón camello'], YB: ['#b58e3a', 'amarillo-marrón'],
    RB: ['#7e3f2a', 'marrón rojizo'], GG: ['#8a9a7b', 'verde grisáceo'], G: ['#3f7f45', 'verde'], BG: ['#2f7f7a', 'azul-verde'],
    B: ['#2e5c9a', 'azul'], BL: ['#9fbfd8', 'azul pálido'], R: ['#b03a2e', 'rojo'], RL: ['#d9776a', 'rojo claro'],
    Y: ['#e3c140', 'amarillo'], YG: ['#a6b042', 'amarillo-verde'], PK: ['#d99aa6', 'rosado'], O: ['#d9822b', 'naranja']
  };
  var GRIS = '#9a9a9a';
  function tokensColor(cod) { return cod ? (String(cod).match(/[A-Za-z0-9]+/g) || []) : []; }
  function nombreColor(cod) {
    if (!cod) return 'sin color registrado';
    var t = tokensColor(cod);
    var nom = t.slice(0, 2).map(function (x) { return ASCHER[x] ? ASCHER[x][1] : 'código ' + x; });
    if (t.length > 1) return nom.join(' / ') + ' (jaspeado)';
    return nom[0] || 'código ' + cod;
  }
  /* devuelve {tipo:'sol', hex} o {tipo:'franja', a, b} */
  function colorDe(cod) {
    var t = tokensColor(cod);
    var h = function (x) { return ASCHER[x] ? ASCHER[x][0] : GRIS; };
    if (!t.length) return { tipo: 'nulo' };
    if (t.length === 1) return { tipo: 'sol', hex: h(t[0]) };
    return { tipo: 'franja', a: h(t[0]), b: h(t[1]) };
  }
  function cssMuestra(cod) {
    var c = colorDe(cod);
    if (c.tipo === 'sol') return c.hex;
    if (c.tipo === 'franja') return 'repeating-linear-gradient(135deg,' + c.a + ' 0 3px,' + c.b + ' 3px 6px)';
    return '#fff';
  }

  /* ================= construcción de fichas ================= */
  function numOrNull(s) { return (s === '' || s == null || isNaN(Number(s))) ? null : Number(s); }

  /* Filas crudas de una ficha -> objeto con cuerdas de nivel 1 y sus grupos.
   * Vacío no es 0: el valor es null salvo que value_status sea "available" y haya número. */
  function construirFicha(filas, gruposManual) {
    var n1 = filas.filter(function (r) { return r.nivel === 1; })
      .sort(function (a, b) { return a.orden - b.orden || (a.cord < b.cord ? -1 : a.cord > b.cord ? 1 : 0); });
    var cuerdas = n1.map(function (r, i) {
      return {
        idx: i, orden: r.orden, cord: r.cord,
        valor: (r.estado === 'available') ? numOrNull(r.valor) : null,
        estado: r.estado, color: r.color || null, gid: r.gid, esp: numOrNull(r.esp), g: -1, subs: []
      };
    });
    var grupos = [];
    if (gruposManual) {
      gruposManual.forEach(function (gm) {
        var g = { k: grupos.length + 1, ini: -1, fin: -1, esp: gm.esp };
        cuerdas.forEach(function (c) { if (c.orden >= gm.primero && c.orden <= gm.ultimo) { if (g.ini < 0) g.ini = c.idx; g.fin = c.idx; c.g = grupos.length; } });
        if (g.ini >= 0) grupos.push(g);
      });
      grupos.forEach(function (g, gi) { g.k = gi + 1; for (var i = g.ini; i <= g.fin; i++) cuerdas[i].g = gi; });
    } else {
      cuerdas.forEach(function (c, i) {
        if (i === 0 || c.gid !== cuerdas[i - 1].gid) grupos.push({ k: grupos.length + 1, ini: i, fin: i, esp: c.esp });
        var g = grupos[grupos.length - 1]; g.fin = i; c.g = grupos.length - 1;
        if (g.esp == null && c.esp != null) g.esp = c.esp; // un valor por grupo; vacío no se estima
      });
    }
    grupos.forEach(function (g) { g.suma = sumaRango(cuerdas, g.ini, g.fin); });
    // subsidiarias (nivel >= 2) colgadas de cuerdas de nivel 1
    var porCord = {}; cuerdas.forEach(function (c) { porCord[c.cord] = c; });
    filas.filter(function (r) { return r.nivel === 2 && r.padre && porCord[r.padre]; })
      .sort(function (a, b) { return a.orden - b.orden; })
      .forEach(function (r) {
        porCord[r.padre].subs.push({ orden: r.orden, valor: (r.estado === 'available') ? numOrNull(r.valor) : null, estado: r.estado, color: r.color || null });
      });
    return { cuerdas: cuerdas, grupos: grupos };
  }
  function sumaRango(cuerdas, ini, fin) {
    var s = 0;
    for (var i = ini; i <= fin; i++) { if (cuerdas[i].valor == null) return null; s += cuerdas[i].valor; }
    return s;
  }

  /* Unidades para la prueba de orden */
  function unidadesGrupos(f) {
    return f.grupos.map(function (g) {
      return { ini: g.ini, fin: g.fin, tam: g.fin - g.ini + 1, suma: g.suma, etq: 'G' + g.k,
        oIni: f.cuerdas[g.ini].orden, oFin: f.cuerdas[g.fin].orden };
    });
  }
  function unidadesColor(f) {
    var us = [];
    f.cuerdas.forEach(function (c, i) {
      var col = c.color || null;
      if (i > 0 && (f.cuerdas[i - 1].color || null) === col) { us[us.length - 1].fin = i; return; }
      us.push({ ini: i, fin: i, col: col });
    });
    return us.map(function (u, k) {
      return { ini: u.ini, fin: u.fin, tam: u.fin - u.ini + 1, suma: sumaRango(f.cuerdas, u.ini, u.fin),
        etq: 'T' + (k + 1) + ' ' + (u.col || 'sin color'), col: u.col, oIni: f.cuerdas[u.ini].orden, oFin: f.cuerdas[u.fin].orden };
    });
  }

  /* ================= prueba exacta de orden ================= */
  var REF_TAM = [[4, 2, 1, 4, 1, 3], [2, 2, 1, 4, 1, 3]];
  var REF_SUM = [[360, 440, 240, 180, 40, 120], [180, 440, 240, 180, 40, 120]];
  function invertir(refs) { return refs.map(function (r) { return r.slice().reverse(); }); }

  function simil(t, r) { // S = 1 − ½·Σ|t/Σt − r/Σr|
    var st = 0, sr = 0, i;
    for (i = 0; i < t.length; i++) { st += t[i]; sr += r[i]; }
    if (!(st > 0) || !(sr > 0)) return NaN;
    var d = 0;
    for (i = 0; i < t.length; i++) d += Math.abs(t[i] / st - r[i] / sr);
    return 1 - 0.5 * d;
  }
  function S(t, refs) {
    var m = -Infinity;
    for (var i = 0; i < refs.length; i++) { var s = simil(t, refs[i]); if (s > m) m = s; }
    return m;
  }
  function permutaciones(n) { // algoritmo de Heap: devuelve las n! permutaciones de 0..n-1
    var a = [], i;
    for (i = 0; i < n; i++) a.push(i);
    var out = [a.slice()], c = new Array(n).fill(0);
    i = 0;
    while (i < n) {
      if (c[i] < i) {
        var k = (i % 2 === 0) ? 0 : c[i];
        var tmp = a[k]; a[k] = a[i]; a[i] = tmp;
        out.push(a.slice());
        c[i]++; i = 0;
      } else { c[i] = 0; i++; }
    }
    return out;
  }
  var PERMS = permutaciones(6); // 720

  /* t: 6 magnitudes (tamaños o sumas). p = fracción de las 720 permutaciones con S >= S real. */
  function pruebaOrden(t, refs) {
    refs = refs || REF_TAM;
    var real = S(t, refs);
    var todas = new Array(PERMS.length), k = 0;
    for (var i = 0; i < PERMS.length; i++) {
      var pp = PERMS[i], v = new Array(6);
      for (var j = 0; j < 6; j++) v[j] = t[pp[j]];
      var s = S(v, refs);
      todas[i] = s;
      if (s >= real - 1e-12) k++;
    }
    return { S: real, k: k, n: PERMS.length, p: k / PERMS.length, todas: todas };
  }
  function ventanas(unidades) {
    var out = [];
    for (var s = 0; s + 6 <= unidades.length; s++) out.push(s);
    return out;
  }

  var api = {
    parseCSV: parseCSV, columnas: columnas, construirFicha: construirFicha, unidadesGrupos: unidadesGrupos, unidadesColor: unidadesColor,
    simil: simil, S: S, permutaciones: permutaciones, PERMS: PERMS, pruebaOrden: pruebaOrden, REF_TAM: REF_TAM, REF_SUM: REF_SUM,
    invertir: invertir, colorDe: colorDe, nombreColor: nombreColor, fmtP: fmtP, fmtNum: fmtNum, ventanas: ventanas
  };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; }
  if (typeof document === 'undefined') { return; }

  /* ================================================================
   *  A partir de aquí, todo es interfaz (solo en el navegador)
   * ================================================================ */
  var $ = function (id) { return document.getElementById(id); };
  var datos = null;          // resultados.json
  var cache = {};            // textos de los CSV por URL (caché en memoria)
  var corpus = null;         // {fichas: Map, quipus: Map, ids: []}
  var corpusPromesa = null;
  var huanuco = null;        // ficha QU1001 con subsidiarias
  var estado = { ficha: null, qid: null, ri: 1, modo: 'grupos', unidades: null, inicio: 0 };

  /* ---------- descarga con progreso ---------- */
  function descargar(url, alProgreso) {
    if (cache[url]) return Promise.resolve(cache[url]);
    return fetch(url, { mode: 'cors' }).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status + ' en ' + url);
      var total = Number(r.headers.get('content-length')) || 0;
      if (!r.body || !r.body.getReader) return r.text().then(function (t) { return t; });
      var lector = r.body.getReader(), partes = [], recibido = 0;
      function paso() {
        return lector.read().then(function (x) {
          if (x.done) return;
          partes.push(x.value); recibido += x.value.length;
          if (alProgreso) alProgreso(recibido, total);
          return paso();
        });
      }
      return paso().then(function () {
        var dec = new TextDecoder('utf-8'), t = '';
        partes.forEach(function (p, i) { t += dec.decode(p, { stream: i < partes.length - 1 }); });
        return t;
      });
    }).then(function (t) { cache[url] = t; return t; });
  }

  function aFilas(texto) {
    var f = parseCSV(texto), ix = columnas(f), out = [];
    for (var i = 1; i < f.length; i++) {
      var r = f[i];
      if (r.length < f[0].length) continue;
      out.push({
        quipu: r[ix.quipu_id], ri: Number(r[ix.record_index]), cord: r[ix.cord_id], orden: Number(r[ix.recorded_order]),
        valor: r[ix.total_value], estado: r[ix.value_status], color: r[ix.color_pattern], nivel: Number(r[ix.okr_level]),
        padre: r[ix.parent_cord_id], gid: r[ix.okr_group_id], esp: r[ix.group_spacing_cm]
      });
    }
    return out;
  }

  /* ---------- dibujo del quipu (SVG) ---------- */
  var tipEl = null;
  function mostrarTip(html, x, y) {
    if (!tipEl) tipEl = $('tip');
    tipEl.innerHTML = html; tipEl.hidden = false;
    var w = tipEl.offsetWidth, h = tipEl.offsetHeight;
    var px = Math.min(Math.max(8, x + 12), window.innerWidth - w - 8);
    var py = (y + 18 + h > window.innerHeight) ? Math.max(8, y - h - 12) : y + 18;
    tipEl.style.left = px + 'px'; tipEl.style.top = py + 'px';
  }
  function ocultarTip() { if (!tipEl) tipEl = $('tip'); tipEl.hidden = true; }

  function textoCuerda(f, c, s) {
    var g = f.grupos[c.g], v;
    if (s != null) {
      var sb = c.subs[s];
      v = sb.valor == null ? '? (sin valor registrado)' : fmtInt(sb.valor);
      return '<b>Subsidiaria ' + c.orden + '.' + (s + 1) + '</b> de la cuerda ' + c.orden + '<br>valor ' + v + ' · color ' + esc(sb.color || 'sin dato') + '<br>fuera de las sumas';
    }
    v = c.valor == null ? '? (sin valor registrado' + (c.estado && c.estado !== 'available' ? ': ' + esc(c.estado) : '') + ')' : fmtInt(c.valor);
    return '<b>Cuerda ' + c.orden + '</b> · valor ' + v + '<br>color ' + esc(c.color || 'sin dato') + ' (' + esc(nombreColor(c.color)) + ')<br>grupo G' + (g ? g.k : '?') +
      (g ? ' · espacio después: ' + (g.esp == null ? 'no registrado' : fmtNum(g.esp, 1) + ' cm') : '');
  }

  function dibujar(cont, f, op) {
    op = op || {};
    var pre = op.prefijo || 'x';
    var cs = f.cuerdas, n = cs.length;
    if (!n) { cont.innerHTML = '<p class="vacio" style="padding:1rem">Esta ficha no tiene cuerdas de nivel 1.</p>'; return; }
    var pitch = n <= 40 ? 28 : n <= 100 ? 18 : n <= 250 ? 11 : 7;
    var pxCm = pitch * 0.45, L = n <= 150 ? 120 : 100;
    var tope = op.macro ? 76 : (op.unidades ? 66 : 54);
    var yM = tope, margen = 30;
    var xs = [], x = margen;
    cs.forEach(function (c, i) {
      if (i > 0 && c.g !== cs[i - 1].g) {
        var gp = f.grupos[cs[i - 1].g];
        x += (gp.esp == null) ? pitch * 0.6 : pitch * 0.25 + gp.esp * pxCm;
      }
      xs.push(x); x += pitch;
    });
    var W = x + margen - pitch + 10;
    var H = yM + L + 78;
    var cw = pitch >= 24 ? 8 : pitch >= 17 ? 6 : pitch >= 11 ? 4 : 3;
    var defs = {}, partes = [];
    function ref(cod) {
      var c = colorDe(cod);
      if (c.tipo === 'sol') return c.hex;
      if (c.tipo === 'nulo') return '#ffffff';
      var id = pre + '-p-' + String(cod).replace(/[^A-Za-z0-9]/g, '_');
      if (!defs[id]) {
        defs[id] = '<pattern id="' + id + '" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">' +
          '<rect width="8" height="4" fill="' + c.a + '"/><rect y="4" width="8" height="4" fill="' + c.b + '"/></pattern>';
      }
      return 'url(#' + id + ')';
    }
    var atenuada = function (c) { return op.depurado && op.atenuarDesde != null && c.g >= op.atenuarDesde; };

    // bandas de unidades (prueba de orden)
    if (op.unidades) {
      op.unidades.forEach(function (u, k) {
        var x1 = xs[u.ini] - pitch / 2 - 1, x2 = xs[u.fin] + pitch / 2 + 1;
        partes.push('<rect x="' + x1 + '" y="' + (yM - 40) + '" width="' + (x2 - x1) + '" height="' + (L + 52) + '" fill="#aa4935" fill-opacity="' + (k % 2 ? 0.07 : 0.15) + '"/>');
        partes.push('<text x="' + ((x1 + x2) / 2) + '" y="14" text-anchor="middle" font-size="12" font-weight="700" fill="#aa4935">U' + (k + 1) + '</text>');
        partes.push('<text x="' + ((x1 + x2) / 2) + '" y="28" text-anchor="middle" font-size="11" fill="#555">n = ' + u.tam + '</text>');
      });
    }
    // macro: estatal y local (solo Huánuco depurado)
    if (op.macro && f.grupos.length >= 4) {
      var g = f.grupos, bloq = [['Estatal', 0, 1], ['Local', 2, 3]];
      bloq.forEach(function (b) {
        var a = g[b[1]], z = g[b[2]];
        var x1 = xs[g[b[1]].ini] - pitch / 2, x2 = xs[z.fin] + pitch / 2;
        var tot = (a.suma != null && z.suma != null) ? a.suma + z.suma : null;
        partes.push('<path d="M' + x1 + ' 30 V24 H' + x2 + ' V30" fill="none" stroke="#111" stroke-width="1.5"/>');
        partes.push('<text x="' + ((x1 + x2) / 2) + '" y="16" text-anchor="middle" font-size="12" font-weight="600" fill="#111">' + b[0] + ' · G' + a.k + ' + G' + z.k + ' = ' + (tot == null ? '?' : fmtInt(tot)) + '</text>');
      });
    }
    // cordón principal
    partes.push('<line x1="10" y1="' + yM + '" x2="' + (W - 10) + '" y2="' + yM + '" stroke="#111" stroke-width="3" stroke-linecap="round"/>');
    // cuerdas
    var verEt = pitch >= 11 && n <= 250;
    var fs = pitch >= 24 ? 12 : pitch >= 17 ? 10 : 9;
    var foco = n <= 60;
    cs.forEach(function (c, i) {
      var cx = xs[i], op1 = atenuada(c) ? 0.28 : 1;
      var aria = 'Cuerda ' + c.orden + ', valor ' + (c.valor == null ? 'desconocido' : c.valor) + ', color ' + (c.color || 'sin dato') + ', grupo ' + (f.grupos[c.g] ? f.grupos[c.g].k : '');
      var s = '<g class="sv-cuerda" data-i="' + i + '" role="img" aria-label="' + esc(aria) + '"' + (foco ? ' tabindex="0"' : '') + ' opacity="' + op1 + '">';
      s += '<rect class="sv-aro" x="' + (cx - pitch / 2) + '" y="' + (yM - 30) + '" width="' + pitch + '" height="' + (L + 30) + '"/>';
      var col = colorDe(c.color);
      s += '<rect x="' + (cx - cw / 2) + '" y="' + yM + '" width="' + cw + '" height="' + L + '" rx="' + (cw / 2) + '" fill="' + ref(c.color) + '" stroke="#111" stroke-opacity="' + (col.tipo === 'nulo' ? 0.45 : 0.6) + '" stroke-width="0.9"' + (col.tipo === 'nulo' ? ' stroke-dasharray="3 2"' : '') + '/>';
      if (verEt) {
        var et = c.valor == null ? '?' : fmtInt(c.valor);
        if (pitch >= 24 && et.length * fs * 0.62 <= pitch + 2) s += '<text x="' + cx + '" y="' + (yM - 9) + '" text-anchor="middle" font-size="' + fs + '" font-weight="600" fill="' + (c.valor == null ? '#aa4935' : '#111') + '">' + et + '</text>';
        else s += '<text x="' + (cx + 3) + '" y="' + (yM - 8) + '" font-size="' + fs + '" font-weight="600" fill="' + (c.valor == null ? '#aa4935' : '#111') + '" transform="rotate(-90 ' + (cx + 3) + ' ' + (yM - 8) + ')">' + et + '</text>';
      }
      s += '</g>';
      partes.push(s);
      if (op.subs && c.subs.length) {
        c.subs.forEach(function (sb, j) {
          var ya = yM + L * 0.32 + j * 4;
          var sx = cx + 12;
          var sc = ref(sb.color);
          var gs = '<g class="sv-cuerda" data-i="' + i + '" data-s="' + j + '" role="img" aria-label="Subsidiaria de la cuerda ' + c.orden + ', valor ' + (sb.valor == null ? 'desconocido' : sb.valor) + '" tabindex="0" opacity="' + (op.depurado ? 0.28 : 1) + '">';
          gs += '<rect class="sv-aro" x="' + (sx - 8) + '" y="' + (ya - 4) + '" width="16" height="56"/>';
          gs += '<path d="M' + cx + ' ' + ya + ' L' + sx + ' ' + (ya + 6)  + '" stroke="#111" stroke-opacity=".6" stroke-width="1.2" fill="none"/>';
          gs += '<rect x="' + (sx - 2) + '" y="' + (ya + 6) + '" width="4" height="46" rx="2" fill="' + sc + '" stroke="#111" stroke-opacity=".6" stroke-width=".9"/>';
          gs += '<text x="' + (sx + 6) + '" y="' + (ya + 34) + '" font-size="10" fill="#111">' + (sb.valor == null ? '?' : fmtInt(sb.valor)) + '</text></g>';
          partes.push(gs);
        });
      }
    });
    // corchetes de grupo
    var yb = yM + L + 14;
    f.grupos.forEach(function (g, gi) {
      var x1 = xs[g.ini] - cw / 2 - 1, x2 = xs[g.fin] + cw / 2 + 1;
      var dim = (op.depurado && op.atenuarDesde != null && gi >= op.atenuarDesde) ? 0.35 : 1;
      var s = '<g opacity="' + dim + '"><path d="M' + x1 + ' ' + (yb - 5) + ' V' + yb + ' H' + x2 + ' V' + (yb - 5) + '" fill="none" stroke="#111" stroke-width="1.2"/>';
      var ancho = x2 - x1;
      if (ancho >= 20 && pitch >= 11) {
        var txt = 'G' + g.k;
        if (op.sumasGrupo && ancho >= 34) txt += ' · ' + (g.suma == null ? '?' : fmtInt(g.suma));
        s += '<text x="' + ((x1 + x2) / 2) + '" y="' + (yb + 15) + '" text-anchor="middle" font-size="11" font-weight="600" fill="#111">' + txt + '</text>';
      }
      if (pitch >= 24 && gi < f.grupos.length - 1) {
        var nx = xs[f.grupos[gi + 1].ini] - cw / 2;
        s += '<text x="' + ((x2 + nx) / 2) + '" y="' + (yb + 32) + '" text-anchor="middle" font-size="10" fill="#555">' + (g.esp == null ? 'espacio ?' : fmtNum(g.esp, 1) + ' cm') + '</text>';
      }
      s += '</g>';
      partes.push(s);
    });
    var tit = op.titulo || 'Quipu';
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + ' ' + H + '" role="group" aria-label="' + esc(tit) + '">' +
      '<defs>' + Object.keys(defs).map(function (k) { return defs[k]; }).join('') + '</defs>' + partes.join('') + '</svg>';
    cont.innerHTML = svg;
    var el = cont.querySelector('svg');
    function datosDe(t) {
      var g = t.closest ? t.closest('.sv-cuerda') : null;
      if (!g) return null;
      var i = Number(g.getAttribute('data-i')), sA = g.getAttribute('data-s');
      return { g: g, i: i, s: sA == null ? null : Number(sA) };
    }
    el.addEventListener('pointermove', function (e) {
      var d = datosDe(e.target);
      if (d) mostrarTip(textoCuerda(f, cs[d.i], d.s), e.clientX, e.clientY); else ocultarTip();
    });
    el.addEventListener('pointerleave', ocultarTip);
    el.addEventListener('focusin', function (e) {
      var d = datosDe(e.target); if (!d) return;
      var r = d.g.getBoundingClientRect();
      mostrarTip(textoCuerda(f, cs[d.i], d.s), r.left, r.top + r.height / 2);
    });
    el.addEventListener('focusout', ocultarTip);
    el.addEventListener('click', function (e) {
      var d = datosDe(e.target);
      if (d && d.s == null && op.alClic) op.alClic(d.i);
    });
    el.addEventListener('keydown', function (e) {
      if ((e.key === 'Enter' || e.key === ' ') && op.alClic) { var d = datosDe(e.target); if (d && d.s == null) { e.preventDefault(); op.alClic(d.i); } }
    });
    return el;
  }

  function leyenda(ul, f, maxN) {
    var cuenta = {};
    f.cuerdas.forEach(function (c) { var k = c.color || ''; cuenta[k] = (cuenta[k] || 0) + 1; });
    f.cuerdas.forEach(function (c) { c.subs.forEach(function (s) { var k = s.color || ''; cuenta[k] = (cuenta[k] || 0) + 1; }); });
    var ks = Object.keys(cuenta).sort(function (a, b) { return cuenta[b] - cuenta[a]; });
    var html = ks.slice(0, maxN || 14).map(function (k) {
      return '<li><span class="mu" style="background:' + cssMuestra(k || null) + (k ? '' : ';border-style:dashed') + '"></span><span><b>' + esc(k || 'sin dato') + '</b> ' + esc(k ? nombreColor(k) : '') + '</span></li>';
    }).join('');
    if (ks.length > (maxN || 14)) html += '<li>… y ' + (ks.length - (maxN || 14)) + ' colores más</li>';
    html += '<li>franjas = jaspeado (por ejemplo W:KB) · gris = código sin mapa · «?» = valor vacío, no 0</li>';
    ul.innerHTML = html;
  }

  /* ---------- Huánuco ---------- */
  function cargarHuanuco() {
    return Promise.all([descargar(URLS.hcords), descargar(URLS.hgrupos)]).then(function (r) {
      var filas = aFilas(r[0]).filter(function (x) { return x.quipu === 'QU1001'; });
      var g = parseCSV(r[1]), ix = columnas(g), man = [];
      for (var i = 1; i < g.length; i++) {
        man.push({ primero: Number(g[i][ix.first_order]), ultimo: Number(g[i][ix.last_order]), esp: numOrNull(g[i][ix.group_spacing_cm]) });
      }
      huanuco = construirFicha(filas, man);
      return huanuco;
    });
  }
  function pintarModelo() {
    if (!huanuco) return;
    var dep = $('depurado').checked;
    dibujar($('lienzo-modelo'), huanuco, { prefijo: 'm', depurado: dep, atenuarDesde: 4, subs: true, macro: dep, sumasGrupo: true, titulo: 'Quipu de Huánuco QU1001: 26 cuerdas en 7 grupos y 2 subsidiarias' });
    leyenda($('leyenda-modelo'), huanuco, 10);
  }

  /* ---------- corpus (carga diferida) ---------- */
  function cargarCorpus() {
    if (corpus) return Promise.resolve(corpus);
    if (corpusPromesa) return corpusPromesa;
    var barra = $('progreso'), txt = $('estado-carga'), re = $('reintentar');
    re.hidden = true;
    txt.textContent = 'Descargando el corpus de open-quipu/quipus @00f56d7…';
    corpusPromesa = descargar(URLS.quipus).then(function (tq) {
      return descargar(URLS.cords, function (rec, total) {
        var mb = (rec / 1048576);
        if (total) { barra.value = Math.min(99, Math.round(rec * 100 / total)); }
        else { barra.removeAttribute('value'); }
        txt.textContent = 'Descargando cords.csv: ' + fmtNum(mb, 1) + ' MB' + (total ? ' de ' + fmtNum(total / 1048576, 1) + ' MB' : '');
      }).then(function (tc) { return [tq, tc]; });
    }).then(function (par) {
      txt.textContent = 'Procesando las cuerdas…';
      return new Promise(function (ok) { setTimeout(function () { ok(par); }, 20); });
    }).then(function (par) {
      var fq = parseCSV(par[0]), iq = columnas(fq), meta = new Map(), ids = [];
      for (var i = 1; i < fq.length; i++) {
        var r = fq[i]; if (r.length < fq[0].length) continue;
        meta.set(r[iq.quipu_id], { alias: r[iq.alias], museo: r[iq.museum], proc: r[iq.provenance], image: r[iq.image_url] });
        ids.push(r[iq.quipu_id]);
      }
      var filas = aFilas(par[1]), fichas = new Map();
      filas.forEach(function (r) {
        var k = r.quipu + '|' + r.ri, a = fichas.get(k);
        if (!a) { a = []; fichas.set(k, a); }
        a.push(r);
      });
      ids.sort();
      corpus = { fichas: fichas, meta: meta, ids: ids };
      barra.value = 100;
      txt.textContent = 'Listo: ' + fmtInt(filas.length) + ' cuerdas de ' + ids.length + ' quipus, leídas en vivo de open-quipu/quipus @00f56d7 (no se guardan).';
      var dl = $('lista-quipus');
      dl.innerHTML = ids.map(function (q) { var m = meta.get(q); return '<option value="' + q + '">' + esc((m.alias || '') + ' · ' + (m.proc || m.museo || '')) + '</option>'; }).join('') + '<option value="QU1001">Huánuco (referencia, no compite)</option>';
      $('buscar').disabled = false; $('cargar').disabled = false;
      return corpus;
    }).catch(function (e) {
      corpusPromesa = null;
      barra.value = 0;
      txt.textContent = 'No se pudo descargar el corpus (' + e.message + '). Revisa tu conexión.';
      re.hidden = false;
      throw e;
    });
    return corpusPromesa;
  }

  /* ---------- explorador ---------- */
  function fichasDe(qid) {
    if (qid === 'QU1001') return [1];
    var out = [];
    if (corpus) corpus.fichas.forEach(function (v, k) { var p = k.split('|'); if (p[0] === qid) out.push(Number(p[1])); });
    return out.sort(function (a, b) { return a - b; });
  }
  function abrir(qid, ri) {
    qid = String(qid || '').trim().toUpperCase();
    if (!/^QU\d{4}$/.test(qid)) { $('estado-carga').textContent = 'Escribe un identificador como QU0136.'; return Promise.resolve(); }
    var p = (qid === 'QU1001') ? (huanuco ? Promise.resolve() : cargarHuanuco()) : cargarCorpus();
    return p.then(function () {
      var ris = fichasDe(qid);
      if (!ris.length) { $('estado-carga').textContent = 'No hay ficha de nivel 1 para ' + qid + ' en la edición Medium.'; return; }
      ri = ri && ris.indexOf(ri) >= 0 ? ri : ris[0];
      var f, meta;
      if (qid === 'QU1001') { f = huanuco; meta = { alias: 'Huánuco (reconstrucción moderna)', museo: 'Material oficial del reto', proc: 'Referencia: no compite en los rankings' }; }
      else { f = construirFicha(corpus.fichas.get(qid + '|' + ri)); meta = corpus.meta.get(qid) || {}; }
      estado.ficha = f; estado.qid = qid; estado.ri = ri; estado.unidades = { grupos: unidadesGrupos(f), color: unidadesColor(f) };
      $('buscar').value = qid;
      var sel = $('ficha');
      $('campo-ficha').hidden = ris.length < 2;
      sel.innerHTML = ris.map(function (x) { return '<option value="' + x + '"' + (x === ri ? ' selected' : '') + '>ficha ' + x + '</option>'; }).join('');
      var nCerosVacios = f.cuerdas.filter(function (c) { return c.valor == null; }).length;
      $('meta').hidden = false;
      $('meta').innerHTML = '<h3>' + esc(qid) + (meta.alias ? ' <small>· ' + esc(meta.alias) + '</small>' : '') + '</h3>' +
        '<p><span class="chip">Museo</span>' + esc(meta.museo || 'sin dato') + '<br><span class="chip">Procedencia</span>' + esc(meta.proc || 'sin dato') +
        '<br><span class="chip">Ficha</span>' + ri + ' · ' + f.cuerdas.length + ' cuerdas de nivel 1 · ' + f.grupos.length + ' grupos · ' + nCerosVacios + ' sin valor («?»)</p>';
      pintarExplorador();
      pintarEvidencia(qid);
      prepararUnidades();
      $('resultado').innerHTML = '';
      $('zona-try11').hidden = true;
      zonaTry11();
    });
  }
  function pintarExplorador() {
    var f = estado.ficha; if (!f) return;
    var us = estado.unidades[estado.modo], sel = us.slice(estado.inicio, estado.inicio + 6);
    dibujar($('lienzo-expl'), f, {
      prefijo: 'e', subs: estado.qid === 'QU1001', sumasGrupo: true, unidades: sel.length === 6 ? sel : null,
      titulo: 'Ficha ' + estado.qid + ', ' + f.cuerdas.length + ' cuerdas de nivel 1', alClic: alClicCuerda
    });
    leyenda($('leyenda-expl'), f, 12);
  }
  function alClicCuerda(i) {
    var us = estado.unidades[estado.modo];
    for (var k = 0; k < us.length; k++) if (i >= us[k].ini && i <= us[k].fin) {
      estado.inicio = Math.max(0, Math.min(k, us.length - 6));
      $('inicio-u').value = String(estado.inicio);
      pintarExplorador();
      return;
    }
  }
  function prepararUnidades() {
    var us = estado.unidades[estado.modo], sel = $('inicio-u');
    var vs = ventanas(us);
    if (!vs.length) {
      sel.innerHTML = '<option value="">Sin 6 unidades consecutivas (' + us.length + ')</option>'; sel.disabled = true;
      $('probar').disabled = true; $('mejor').disabled = !(estado.unidades.grupos.length >= 6 || estado.unidades.color.length >= 6);
      estado.inicio = 0; return;
    }
    if (estado.inicio > vs[vs.length - 1]) estado.inicio = 0;
    sel.innerHTML = vs.map(function (s) {
      var u = us[s], z = us[s + 5];
      return '<option value="' + s + '">' + (estado.modo === 'grupos' ? 'G' + (s + 1) : 'tramo ' + (s + 1)) + ' · cuerdas ' + u.oIni + '–' + z.oFin + '</option>';
    }).join('');
    sel.value = String(estado.inicio); sel.disabled = false;
    $('probar').disabled = false;
    $('mejor').disabled = !(estado.unidades.grupos.length >= 6 || estado.unidades.color.length >= 6);
    $('ejemplo-hnc').disabled = false;
  }

  function pintarEvidencia(qid) {
    var cont = $('evidencia'), ev = (datos && datos.evidencia && datos.evidencia[qid]) || [];
    var cand = datos && datos.candidatos && datos.candidatos.filter(function (c) { return c.id === qid; })[0];
    var h = '<h3>Evidencia que tenemos para ' + esc(qid) + '</h3>';
    if (qid === 'QU1001') {
      h += '<p>Es la <b>referencia</b>: no compite en los rankings. Controles: su bloque local (cuerdas 7–21) se recupera como 6 tramos de color (4-2-1-4-1-3) y su unidad es el 40 (' + esc(datos && datos.huanuco ? datos.huanuco.unidad1pct : '') + ').</p>';
    } else if (!cand && !ev.length) {
      h += '<p class="vacio">Sin evidencia destacada en nuestros intentos. Eso no prueba que no tenga estructura: muchas fichas no fueron evaluables (valores faltantes) y cada método evalúa un subconjunto distinto.</p>';
    } else {
      if (cand) {
        var ap = Object.keys(cand.celdas).map(function (k) {
          var m = datos.metodos.filter(function (x) { return x.id === k; })[0];
          return '<span class="chip">' + esc(m ? m.intento + ' · ' + m.nombre : k) + ' (' + esc(String(cand.celdas[k]).replace('.', ',')) + ')</span>';
        }).join(' ');
        h += '<p><b>' + cand.apoyos + ' apoyo' + (cand.apoyos === 1 ? '' : 's') + ' entre los métodos</b> ' + ap + '</p>';
      }
      if (ev.length) h += '<ul>' + ev.map(function (e) { return '<li class="tipo-' + esc(e.tipo) + '">' + esc(e.texto) + '<span class="fuente">' + esc(e.fuente) + '</span></li>'; }).join('') + '</ul>';
    }
    cont.innerHTML = h + '<p class="nota">Estructura compatible, nunca traducción. Los apoyos son orientativos: los métodos no son independientes.</p>';
  }

  /* ---------- prueba en vivo ---------- */
  function tablaUnidades(sel) {
    var h = '<div class="tabla-caja"><table><caption class="sr">Las 6 unidades elegidas</caption><thead><tr><th scope="col">Unidad</th><th scope="col">Cuerdas</th><th scope="col">Tamaño</th><th scope="col">Suma</th></tr></thead><tbody>';
    sel.forEach(function (u, k) {
      h += '<tr><th scope="row">U' + (k + 1) + ' · ' + esc(u.etq) + '</th><td>' + u.oIni + '–' + u.oFin + '</td><td>' + u.tam + '</td><td>' + (u.suma == null ? '?' : fmtInt(u.suma)) + '</td></tr>';
    });
    return h + '</tbody></table></div>';
  }
  function histograma(res) {
    var w = 560, h = 190, mL = 36, mB = 34, mT = 10, nb = 24;
    var xs = res.todas.filter(function (v) { return !isNaN(v); });
    var mn = Math.min.apply(null, xs), mx = Math.max.apply(null, xs);
    if (mx - mn < 1e-9) { mn -= 0.01; }
    var bins = new Array(nb).fill(0), ancho = (mx - mn) / nb;
    xs.forEach(function (v) { var b = Math.min(nb - 1, Math.floor((v - mn) / ancho)); bins[b]++; });
    var maxB = Math.max.apply(null, bins), pw = (w - mL - 10) / nb;
    var X = function (v) { return mL + (v - mn) / (mx - mn) * (w - mL - 10); };
    var s = '<svg viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="Histograma de S en las 720 permutaciones; la barra terracota marca los órdenes con S mayor o igual que el real">';
    bins.forEach(function (c, i) {
      var x0 = mn + i * ancho, alto = c / maxB * (h - mB - mT);
      var cae = x0 + ancho > res.S - 1e-12;
      s += '<rect x="' + (mL + i * pw + 1) + '" y="' + (h - mB - alto) + '" width="' + (pw - 2) + '" height="' + alto + '" fill="' + (cae ? '#aa4935' : '#111') + '" fill-opacity="' + (cae ? 1 : 0.75) + '"><title>S de ' + fmtNum(x0, 2) + ' a ' + fmtNum(x0 + ancho, 2) + ': ' + c + ' de 720</title></rect>';
    });
    s += '<line x1="' + mL + '" y1="' + (h - mB) + '" x2="' + (w - 10) + '" y2="' + (h - mB) + '" stroke="#111"/>';
    var xr = X(res.S);
    s += '<line x1="' + xr + '" y1="' + mT + '" x2="' + xr + '" y2="' + (h - mB) + '" stroke="#aa4935" stroke-width="2" stroke-dasharray="5 3"/>';
    s += '<text x="' + Math.min(xr + 4, w - 120) + '" y="' + (mT + 12) + '" font-size="12" font-weight="700" fill="#aa4935">S real = ' + fmtNum(res.S, 3) + '</text>';
    for (var t = 0; t <= 4; t++) {
      var v = mn + (mx - mn) * t / 4, xx = X(v);
      s += '<line x1="' + xx + '" y1="' + (h - mB) + '" x2="' + xx + '" y2="' + (h - mB + 4) + '" stroke="#111"/><text x="' + xx + '" y="' + (h - mB + 17) + '" text-anchor="middle" font-size="11" fill="#555">' + fmtNum(v, 2) + '</text>';
    }
    s += '<text x="' + (mL + (w - mL) / 2) + '" y="' + (h - 4) + '" text-anchor="middle" font-size="11" fill="#555">S de cada una de las 720 ordenaciones (más a la derecha = más parecida a Huánuco)</text>';
    s += '<text x="4" y="' + (mT + 10) + '" font-size="10" fill="#555">n.º</text></svg>';
    return s;
  }
  function probarVentana(modo, inicio) {
    var us = estado.unidades[modo], sel = us.slice(inicio, inicio + 6);
    if (sel.length < 6) return null;
    var tam = sel.map(function (u) { return u.tam; });
    var r = pruebaOrden(tam, REF_TAM), rinv = pruebaOrden(tam, invertir(REF_TAM));
    var sumas = sel.map(function (u) { return u.suma; });
    var rs = null, rsinv = null;
    if (sumas.every(function (x) { return x != null; }) && sumas.reduce(function (a, b) { return a + b; }, 0) > 0) { rs = pruebaOrden(sumas, REF_SUM); rsinv = pruebaOrden(sumas, invertir(REF_SUM)); }
    return { sel: sel, tam: tam, r: r, rinv: rinv, rs: rs, rsinv: rsinv };
  }
  function empates(r) {
    // ordenaciones distintas de la misma secuencia de tamaños: la identidad más las que repiten tamaño
    return r.k;
  }
  function mostrarPrueba() {
    var v = probarVentana(estado.modo, estado.inicio);
    var out = $('resultado');
    if (!v) { out.innerHTML = '<p class="vacio">Hacen falta 6 unidades consecutivas.</p>'; return; }
    var r = v.r;
    var h = '<p class="grande">p = <em>' + r.k + ' / ' + r.n + '</em> = ' + fmtP(r.p) + '</p>';
    h += '<p>Tamaños elegidos <b>' + v.tam.join('-') + '</b> frente a la referencia <b>4-2-1-4-1-3</b> (o 2-2-1-4-1-3): S = <b>' + fmtNum(r.S, 3) + '</b>. ' +
      'De las 720 maneras de ordenar estas seis unidades, <b>' + r.k + '</b> son tan parecidas a Huánuco como el orden real' +
      (r.k > 1 ? ' (cuenta el orden real y las que solo cambian de sitio unidades del mismo tamaño)' : ' (solo el orden real)') + '.</p>';
    h += histograma(r);
    h += tablaUnidades(v.sel);
    h += '<p class="contraste">Control de orden invertido (referencia 3-1-4-1-2-4): p = ' + v.rinv.k + ' / 720 = ' + fmtP(v.rinv.p) + '. ';
    if (v.rs) h += 'Con las sumas por unidad (referencia 360:440:240:180:40:120): S = ' + fmtNum(v.rs.S, 3) + ', p = ' + v.rs.k + ' / 720 = ' + fmtP(v.rs.p) + '.';
    else h += 'Con las sumas por unidad: no evaluable, alguna unidad tiene un valor «?» (un vacío no es 0).';
    h += '</p>';
    out.innerHTML = h;
  }
  function todasVentanas() {
    var filas = [];
    ['grupos', 'color'].forEach(function (m) {
      var us = estado.unidades[m];
      ventanas(us).forEach(function (s) {
        var tam = us.slice(s, s + 6).map(function (u) { return u.tam; });
        var r = pruebaOrden(tam, REF_TAM);
        filas.push({ modo: m, s: s, p: r.p, k: r.k, S: r.S, tam: tam, oIni: us[s].oIni, oFin: us[s + 5].oFin });
      });
    });
    filas.sort(function (a, b) { return a.p - b.p || b.S - a.S; });
    var W = filas.length, esp = 0.05 * W, ge = filas.filter(function (x) { return x.p <= 0.05; }).length;
    var h = '<p class="grande">' + W + ' ventanas probadas, ' + ge + ' con p ≤ 0,05 <small>(por azar se esperarían ≈ ' + fmtNum(esp, 1) + ')</small></p>';
    if (!W) { $('resultado').innerHTML = '<p class="vacio">Esta ficha no tiene 6 unidades consecutivas.</p>'; return; }
    h += '<div class="tabla-caja"><table><caption class="sr">Las 8 ventanas con menor p</caption><thead><tr><th scope="col">Ventana</th><th scope="col">Tamaños</th><th scope="col">S</th><th scope="col">p</th></tr></thead><tbody>';
    filas.slice(0, 8).forEach(function (x, i) {
      h += '<tr><th scope="row"><button type="button" class="fila-clic" data-m="' + x.modo + '" data-s="' + x.s + '">' + (x.modo === 'grupos' ? 'grupos' : 'tramos') + ' · cuerdas ' + x.oIni + '–' + x.oFin + '</button></th><td>' + x.tam.join('-') + '</td><td>' + fmtNum(x.S, 3) + '</td><td>' + fmtP(x.p) + '</td></tr>';
    });
    h += '</tbody></table></div><p class="nota">Elegir la mejor de W ventanas infla el hallazgo: úsalo para explorar, no como evidencia. Haz clic en una fila para ver su prueba completa.</p>';
    $('resultado').innerHTML = h;
  }
  function rangoUnidades(us, a, b) { // ventana de 6 unidades que cae entera dentro de las cuerdas a-b
    var dentro = [];
    us.forEach(function (u, k) { if (u.oIni >= a && u.oFin <= b) dentro.push(k); });
    return dentro.length === 6 ? dentro[0] : -1;
  }
  function seleccionar(modo, s) {
    estado.modo = modo; estado.inicio = s;
    document.querySelector('input[name="modo"][value="' + modo + '"]').checked = true;
    prepararUnidades(); pintarExplorador(); mostrarPrueba();
  }
  function zonaTry11() {
    var cont = $('zona-try11');
    var z = datos && datos.zonas && datos.zonas[estado.qid + '|' + estado.ri];
    if (!z || !z.length) { cont.hidden = true; return; }
    cont.hidden = false;
    cont.innerHTML = '<b>try-11 reporta ' + z.length + ' zona' + (z.length > 1 ? 's' : '') + ' de 6 unidades con p ≤ 0,05 en esta ficha:</b> ' + z.slice(0, 3).map(function (q, i) {
      return '<button type="button" class="btn sec" data-z="' + i + '">cuerdas ' + q.inicio + '–' + q.fin + (q.variante ? ' (' + esc(q.variante) + ')' : '') + '</button>';
    }).join(' ');
    cont.querySelectorAll('button').forEach(function (b) {
      b.addEventListener('click', function () {
        var q = z[Number(b.getAttribute('data-z'))];
        var sg = rangoUnidades(estado.unidades.grupos, q.inicio, q.fin), sc = rangoUnidades(estado.unidades.color, q.inicio, q.fin);
        if (sg >= 0) seleccionar('grupos', sg); else if (sc >= 0) seleccionar('color', sc);
        else $('resultado').innerHTML = '<p class="vacio">No logramos reconstruir esa zona con unidades de grupo o de color en el navegador; abre try-11/out/zonas_orden.csv.</p>';
      });
    });
  }

  /* ---------- secciones alimentadas por resultados.json ---------- */
  function pintarCifras() {
    $('cifras').innerHTML = (datos.cifras_clave || []).map(function (c) {
      return '<li><span class="valor">' + esc(c.valor) + '</span><span class="texto">' + esc(c.texto) + '</span></li>';
    }).join('');
    $('pie-generado').textContent = 'Resultados derivados generados el ' + datos.generado + ' con scripts/exportar_web.py a partir de las salidas versionadas de los intentos.';
  }
  function barra2(pct, acento) { return '<div class="pista"><div class="b' + (acento ? ' acento' : '') + '" style="width:' + Math.max(0.5, pct) + '%"></div></div>'; }
  function pintarControles() {
    $('controles').innerHTML = (datos.controles || []).map(function (c) {
      var h = '<article class="tarjeta"><span class="etq' + (c.entre_fichas ? ' entre' : '') + '">' + (c.entre_fichas ? 'Entre fichas' : 'Dentro de la ficha') + '</span><h4>' + esc(c.titulo) + '</h4>';
      if (c.iguales != null) {
        var tot = c.iguales + c.cercanas + c.distintas + c.nulos || 1;
        h += '<div class="apilada" role="img" aria-label="' + c.iguales + ' iguales, ' + c.cercanas + ' cercanas, ' + c.distintas + ' distintas, ' + c.nulos + ' sin valor">' +
          '<span class="s-ig" style="width:' + c.iguales / tot * 100 + '%"></span><span class="s-ce" style="width:' + c.cercanas / tot * 100 + '%"></span><span class="s-di" style="width:' + c.distintas / tot * 100 + '%"></span><span class="s-nu" style="width:' + c.nulos / tot * 100 + '%"></span></div>' +
          '<div class="mini-leyenda">iguales ' + c.iguales + ' · cercanas ' + c.cercanas + ' · distintas ' + c.distintas + ' · sin valor ' + c.nulos + ' (no se imputa 0)</div>';
      }
      h += '<p>' + esc(c.detalle) + '</p>';
      if (c.real != null && c.azar != null) h += '<p>Real <b>' + fmtNum(c.real) + '</b> · azar <b>' + fmtNum(c.azar) + '</b></p>';
      if (c.p != null) h += '<p class="p">p ' + pEq(c.p) + (c.q != null ? ' · q = ' + fmtP(c.q) : '') + '</p>';
      h += '<p class="fuente">Publicado en: ' + esc(c.publicado) + ' · ' + esc(c.fuente) + '</p></article>';
      return h;
    }).join('') || '<p class="vacio">No se encontraron las salidas de los controles.</p>';
  }
  function pintarPotencia() {
    var p = datos.potencia, el = $('potencia');
    if (!p || !p.barras) { el.innerHTML = '<p class="vacio">Sin datos de potencia.</p>'; return; }
    var h = '<p>Insertamos el bloque local de Huánuco (cuerdas 7–21) en 100 fichas reales, a escala 1, y contamos con qué frecuencia el nulo que conserva el redondeo lo marca con p ≤ 0,05.</p><div class="barras">';
    p.barras.forEach(function (b, i) {
      var pct = b.valor * 100, dentro = pct > 80;
      h += '<div class="fila-barra"><span class="nombre">' + esc(b.etiqueta) + '</span><div class="pista"><div class="b' + (i === p.barras.length - 1 ? ' acento' : '') + '" style="width:' + Math.max(0.5, pct) + '%"></div>' +
        '<span class="num" style="' + (dentro ? 'right:calc(' + (100 - pct) + '% + .4rem);color:#fff' : 'left:' + pct + '%') + '">' + fmtNum(pct, 0) + ' %</span></div></div>';
    });
    h += '</div><p class="nota">' + esc(p.nulo) + '. Con 100 anfitrionas por fila. A escala 1/10 la detección se mantiene (N3c: ' + fmtNum((p.por_escala.filter(function (x) { return x.escala === '1/10'; })[0] || {}).n3c * 100, 0) + ' %). Un señuelo (mismas unidades barajadas) queda mucho más bajo: la prueba distingue el orden.</p>';
    el.innerHTML = h;
  }
  function pintarEscalera() {
    $('escalera').innerHTML = (datos.escalera || []).map(function (g) {
      if (!g.items.length) return '';
      var h = '<div class="grupo-esc"><h4>' + esc(g.titulo) + '</h4>';
      g.items.forEach(function (it) {
        var mx = Math.max(it.real || 0, it.azar || 0) || 1, pos = g.id === 'positivos' && it.p != null && it.p <= 0.05;
        h += '<div class="par"><div class="nombre">' + esc(it.etiqueta) + '<small>' + esc(it.nulo || it.nota || '') + '</small></div><div>' +
          '<div class="pista" title="real">' + '<div class="b' + (pos ? ' acento' : '') + '" style="width:' + Math.max(0.6, (it.real || 0) / mx * 100) + '%"></div></div>' +
          '<div class="pista" title="azar"><div class="b azar" style="width:' + Math.max(0.6, (it.azar || 0) / mx * 100) + '%"></div></div>' +
          '<div class="valores">Real <b>' + fmtNum(it.real) + '</b>' + (it.n ? ' de ' + fmtInt(it.n) + ' fichas' : '') + ' · azar <b>' + fmtNum(it.azar) + '</b> · p ' + pEq(it.p) + '</div></div></div>';
      });
      return h + '</div>';
    }).join('');
  }
  function celdaNombre(m) { return m.intento + ' · ' + m.nombre; }
  var matrizTodo = false;
  function pintarMatriz() {
    var ms = datos.metodos || [], filas = datos.candidatos || [];
    var vis = matrizTodo ? filas : filas.filter(function (c) { return c.apoyos >= 2; });
    var h = '<table class="matriz"><caption class="sr">Quipus por número de métodos que los respaldan</caption><thead><tr><th scope="col">Quipu</th><th scope="col">Apoyos</th>' +
      ms.map(function (m) { return '<th scope="col" title="' + esc(celdaNombre(m)) + '"><span class="v">' + esc(celdaNombre(m)) + '</span></th>'; }).join('') + '</tr></thead><tbody>';
    vis.forEach(function (c) {
      h += '<tr data-q="' + esc(c.id) + '"><th scope="row"><button type="button" class="qid" data-q="' + esc(c.id) + '">' + esc(c.id) + '</button><span class="prov">' + esc(c.procedencia || c.museo || '') + '</span></th>' +
        '<td class="ap' + (c.apoyos >= 3 ? ' ap3' : '') + '">' + c.apoyos + '</td>' +
        ms.map(function (m) {
          var v = c.celdas[m.id];
          return '<td>' + (v ? '<span class="pt" role="img" aria-label="' + esc(celdaNombre(m) + ': ' + String(v).replace('.', ',')) + '" title="' + esc(String(v).replace('.', ',')) + '"></span>' : '') + '</td>';
        }).join('') + '</tr>';
    });
    $('matriz').innerHTML = h + '</tbody></table>';
    $('mas-filas').textContent = matrizTodo ? 'Mostrar solo los de 2 o más apoyos' : 'Mostrar los ' + filas.length + ' quipus';
    $('matriz').querySelectorAll('tr[data-q]').forEach(function (tr) {
      tr.addEventListener('click', function () { irAlExplorador(tr.getAttribute('data-q')); });
    });
    var c = datos.consenso || {};
    $('lead-cand').textContent = 'Cada punto es un método que respalda al quipu (pasa el cursor para ver el valor). ' + (c.n_3_apoyos != null ? c.n_3_apoyos + ' quipus tienen 3 apoyos, cuando por azar se esperarían ' + fmtNum(c.azar_3_apoyos, 2) + '; ' + c.n_2_o_mas + ' tienen 2 o más, frente a ' + fmtNum(c.azar_2_o_mas, 1) + '. ' : '') + 'Haz clic en una fila para abrirla en el explorador.';
    $('nota-consenso').textContent = c.nota || '';
  }
  /* ---------- try-11, try-12, top 5, mentor y línea -m ---------- */
  function pct1(x) { return x == null ? '—' : fmtNum(x * 100, 1) + ' %'; }
  function porRegla(lista, r) { return (lista || []).filter(function (x) { return x.regla === r; })[0]; }

  function pintarKfg() {
    var k = datos.kfg, el = $('kfg');
    if (!k) { el.innerHTML = '<p class="vacio">Sin las salidas de try-12.</p>'; return; }
    var r2 = porRegla(k.reglas, 'R2'), r0 = porRegla(k.reglas, 'R0');
    var h = '<article class="tarjeta ancha"><span class="etq entre">Control externo</span><h4>Contrastamos nuestro detector de sumas con el Khipu Field Guide</h4>' +
      '<p>El KFG publica sus propias sumas colgante-colgante. Las comparamos ficha por ficha (' + fmtInt(r2.n_fichas) + ' fichas cruzadas) y miramos qué parte de las suyas recuperamos.</p>' +
      '<div class="tiles"><div class="tile"><b>' + fmtNum(r2.spearman, 2) + '</b><span>Spearman entre nuestro conteo de sumas por ficha y el del KFG (regla R2)</span></div>' +
      '<div class="tile"><b>' + pct1(r0.recall_mapeadas) + ' → ' + pct1(r2.recall_mapeadas) + '</b><span>recall sobre las sumas mapeadas al pasar de R0 a R2 (cero verificado)</span></div></div>' +
      '<div class="barras">';
    k.reglas.forEach(function (r) {
      var pc = r.recall_mapeadas * 100, dentro = pc > 80, acento = r.regla === k.principal;
      h += '<div class="fila-barra"><span class="nombre">' + esc(r.regla + ' · ' + r.nombre) + '<small class="chico-b">r = ' + fmtNum(r.spearman, 2) + ' · ' + fmtInt(r.recuperadas) + ' de ' + fmtInt(r.kfg_sumas) + ' sumas del KFG</small></span>' +
        '<div class="pista"><div class="b' + (acento ? ' acento' : '') + '" style="width:' + pc + '%"></div><span class="num" style="' + (dentro ? 'right:calc(' + (100 - pc) + '% + .4rem);color:#fff' : 'left:' + pc + '%') + '">' + fmtNum(pc, 1) + ' %</span></div></div>';
    });
    h += '</div><p class="nota">Recall sobre las sumas del KFG cuyo índice de grupo se pudo mapear a nuestra ficha. La precisión global es ' + pct1(r2.precision) + ': detectamos más sumas (' + fmtInt(r2.nuestras_sumas) + ') que el KFG (' + fmtInt(r2.kfg_sumas) + '), así que el conteo solo no prueba nada; hace falta un nulo.</p>';
    if (k.auditoria) h += '<p class="fuente">Auditoría de candidatos: ' + k.auditoria.n + ' fichas, ' + k.auditoria.con_advertencias + ' con advertencias (' + k.auditoria.duplicados + ' en familias de duplicados, ' + k.auditoria.mas_de_la_mitad_rotas + ' con más de la mitad de las cuerdas rotas) · ' + esc(k.auditoria.fuente) + '</p>';
    h += '<p class="fuente">' + esc(k.fuente) + '</p></article>';
    if (k.direccion) h += pintarDireccion(k.direccion);
    el.innerHTML = h;
  }

  /* Gráfico SVG: % de sumas con el total a la izquierda, real frente a cada nulo (gráfico de puntos con ±2 DE del nulo) */
  function pintarDireccion(d) {
    var w = 300, mL = 14, mR = 22, lo = 0.46, hi = 0.575, top = 40, rowH = 50;
    var X = function (v) { return mL + (v - lo) / (hi - lo) * (w - mL - mR); };
    var filas = [{ et: 'Real (corpus, regla R2)', v: d.real, real: true }].concat(d.nulos.map(function (n) { return { et: 'Nulo · ' + n.etiqueta.toLowerCase(), v: n.media, sd: n.sd }; }));
    var h = top + filas.length * rowH + 34, y50 = X(0.5);
    var s = '<svg viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="' + esc('Porcentaje de sumas con el total a la izquierda: real ' + pct1(d.real) + '; ' + d.nulos.map(function (n) { return n.etiqueta.toLowerCase() + ' ' + pct1(n.media); }).join('; ')) + '">';
    s += '<line x1="' + y50 + '" y1="' + (top - 10) + '" x2="' + y50 + '" y2="' + (h - 30) + '" stroke="#555" stroke-dasharray="4 3"/>';
    s += '<text x="' + y50 + '" y="' + (top - 16) + '" text-anchor="middle" font-size="12.5" fill="#555">50 %: sin dirección</text>';
    filas.forEach(function (f, i) {
      var y0 = top + i * rowH, yl = y0 + 30, x = X(f.v), col = f.real ? '#aa4935' : '#111';
      s += '<text x="' + mL + '" y="' + (y0 + 10) + '" font-size="14" font-weight="' + (f.real ? 700 : 400) + '" fill="#111" class="halo">' + esc(f.et) + '</text>';
      s += '<line x1="' + y50 + '" y1="' + yl + '" x2="' + x + '" y2="' + yl + '" stroke="' + col + '" stroke-width="3"/>';
      if (f.sd != null) s += '<line x1="' + X(f.v - 2 * f.sd) + '" y1="' + yl + '" x2="' + X(f.v + 2 * f.sd) + '" y2="' + yl + '" stroke="#9a9a9a" stroke-width="1.5"/>' +
        '<line x1="' + X(f.v - 2 * f.sd) + '" y1="' + (yl - 5) + '" x2="' + X(f.v - 2 * f.sd) + '" y2="' + (yl + 5) + '" stroke="#9a9a9a"/><line x1="' + X(f.v + 2 * f.sd) + '" y1="' + (yl - 5) + '" x2="' + X(f.v + 2 * f.sd) + '" y2="' + (yl + 5) + '" stroke="#9a9a9a"/>';
      s += '<circle cx="' + x + '" cy="' + yl + '" r="6.5" fill="' + col + '" stroke="#fff" stroke-width="1.5"/>';
      var der = f.v >= 0.5, tx = der ? x + (f.sd != null ? 2 * f.sd / (hi - lo) * (w - mL - mR) : 0) + 11 : x - (f.sd != null ? 2 * f.sd / (hi - lo) * (w - mL - mR) : 0) - 11;
      s += '<text x="' + tx + '" y="' + (yl + 4.5) + '" text-anchor="' + (der ? 'start' : 'end') + '" font-size="14.5" font-weight="700" fill="' + col + '" class="halo">' + fmtNum(f.v * 100, 1) + ' %</text>';
    });
    var ya = h - 30;
    s += '<line x1="' + mL + '" y1="' + ya + '" x2="' + (w - mR) + '" y2="' + ya + '" stroke="#111"/>';
    [0.46, 0.48, 0.50, 0.52, 0.54, 0.56].forEach(function (v) {
      s += '<line x1="' + X(v) + '" y1="' + ya + '" x2="' + X(v) + '" y2="' + (ya + 4) + '" stroke="#111"/><text x="' + X(v) + '" y="' + (ya + 17) + '" text-anchor="middle" font-size="12.5" fill="#555">' + Math.round(v * 100) + ' %</text>';
    });
    s += '</svg>';
    var sup = d.real - 0.5, ret = d.nulos.map(function (n) { return '<b>' + Math.max(0, Math.round((n.media - 0.5) / sup * 100)) + ' %</b> con «' + esc(n.etiqueta.toLowerCase()) + '»'; });
    return '<article class="tarjeta ancha"><span class="etq">Dirección de las sumas</span><h4>¿Hacia dónde está el total? Solo el orden mayor lo explica</h4>' +
      '<p>Porcentaje de sumas colgante-colgante cuyo total queda a la izquierda de sus sumandos, en ' + fmtInt(d.n_fichas) + ' fichas. Los puntos son medias de los nulos y la barra gris marca ±2 desviaciones.</p>' +
      '<div class="svg-caja">' + s + '</div>' +
      '<p class="mensaje">La dirección vive en el orden mayor (mentor M6): al permutar los grupos completos el exceso sobre 50 % se pierde; al barajar dentro del grupo casi no.</p>' +
      '<p class="nota">Del exceso sobre 50 % del corpus real se conserva ' + ret.join(', ') + '. Con ' + fmtInt(d.replicas) + ' réplicas, p = ' + fmtP(d.nulos[0].p) + ' es el mínimo alcanzable. ' +
      (d.fichas_q10 === 0 ? 'Ninguna ficha pasa BH (q ≤ 0,10) con ninguno de los tres nulos: es un resultado del corpus completo, no de una ficha.' : '') + '</p>' +
      '<p class="fuente">' + esc(d.fuente) + '</p></article>';
  }

  function pintarCero() {
    var c = datos.cero, el = $('cero');
    if (!c) { el.innerHTML = '<p class="vacio">Sin las salidas de try-11.</p>'; return; }
    var r0 = porRegla(c.puruchuco, 'R0'), r1 = porRegla(c.puruchuco, 'R1'), r2 = porRegla(c.puruchuco, 'R2'), cr2 = c.corpus.R2, cr1 = c.corpus.R1;
    var h = '<article class="tarjeta ancha"><span class="etq">Regla validada</span><h4>Sin nudos = 0, pero solo en cuerdas enteras</h4>' +
      '<p>El mentor dijo «sin nudos = 0» (M10). Una cuerda rota puede haber perdido la parte donde se anotan las unidades, así que el cero solo vale si la terminación es entera (K, U o D). La probamos con la suma publicada de Puruchuco: A + B + C de UR068 frente a UR067 y UR066 (' + r2.posiciones + ' comparaciones por regla).</p>' +
      '<div class="tiles"><div class="tile"><b>' + fmtInt(cr2.ceros) + '</b><span>ceros verificados en el corpus (R1 habría puesto ' + fmtInt(cr1.ceros) + ', rotas incluidas)</span></div>' +
      '<div class="tile"><b>+' + (r2.iguales - r0.iguales) + '</b><span>posiciones exactas de Puruchuco frente a R0</span></div>' +
      '<div class="tile"><b>' + r1.distintas + ' → ' + r2.distintas + '</b><span>errores introducidos: R1 frente a R2</span></div></div>';
    h += '<div class="tabla-caja"><table class="mini"><caption class="sr">Cotejo por posición de la suma publicada de Puruchuco, por regla de valor</caption><thead><tr><th scope="col">Regla</th><th scope="col">iguales</th><th scope="col">cercanas</th><th scope="col">distintas</th><th scope="col">no evaluables</th></tr></thead><tbody>';
    c.puruchuco.forEach(function (r) {
      h += '<tr' + (r.regla === 'R2' ? ' class="dest"' : '') + '><th scope="row">' + esc(r.regla) + '</th><td>' + r.iguales + '</td><td>' + r.cercanas + '</td><td>' + r.distintas + '</td><td>' + r.no_evaluables + '</td></tr>';
    });
    h += '</tbody></table></div><p class="mini-leyenda">' + c.puruchuco.map(function (r) { return esc(r.nombre); }).join(' · ') + '</p><div class="apiladas">';
    c.puruchuco.forEach(function (r) {
      var t = r.posiciones || 1;
      h += '<div class="ap-fila"><span class="ap-et">' + esc(r.regla) + '</span><div class="apilada" role="img" aria-label="' + esc(r.regla + ': ' + r.iguales + ' iguales, ' + r.cercanas + ' cercanas, ' + r.distintas + ' distintas, ' + r.no_evaluables + ' no evaluables') + '">' +
        '<span class="s-ig" style="width:' + r.iguales / t * 100 + '%"></span><span class="s-ce" style="width:' + r.cercanas / t * 100 + '%"></span><span class="s-di" style="width:' + r.distintas / t * 100 + '%"></span><span class="s-nu" style="width:' + r.no_evaluables / t * 100 + '%"></span></div></div>';
    });
    h += '<div class="mini-leyenda">negro = iguales · terracota = cercanas · rayado = distintas · gris = no evaluables (valor vacío; no se imputa 0)</div></div>' +
      '<p class="nota">R2 da al menos una suma de grupo nueva a ' + fmtInt(cr2.fichas_ganan_grupo) + ' de ' + fmtInt(cr2.n_fichas) + ' fichas (' + fmtInt(cr2.grupos_ganados) + ' grupos). Cada ficha rota se mantiene como «?».</p>' +
      '<p class="fuente">' + esc(c.fuente) + '</p></article>';
    el.innerHTML = h;
  }

  function pintarOrdenMM() {
    var o = datos.orden_mayor_menor, el = $('ordenmm');
    if (!o) { el.innerHTML = '<p class="vacio">Sin las salidas de try-11.</p>'; return; }
    var mx = Math.max.apply(null, o.items.map(function (i) { return i.z; })) || 1;
    var h = '<p class="lead">Cuánto exceso hay sobre el azar (z) cuando el nulo permuta <b>grupos completos</b> (orden mayor) o <b>cuerdas dentro de su grupo</b> (orden menor). Regla R2, todas las regiones, ' + fmtInt(o.permutaciones) + ' permutaciones por ficha.</p><div class="grupo-esc">';
    o.items.forEach(function (i) {
      var mayor = i.orden === 'mayor';
      h += '<div class="par"><div class="nombre">' + esc(i.etiqueta) + '<small>orden ' + esc(i.orden) + ' · ' + esc(i.id) + '</small></div><div>' +
        '<div class="pista" title="z"><div class="b' + (mayor ? ' acento' : '') + '" style="width:' + Math.max(0.6, i.z / mx * 100) + '%"></div></div>' +
        '<div class="valores">z = <b>' + fmtNum(i.z, 1) + '</b> · observados <b>' + fmtInt(i.observados) + '</b> frente a ' + fmtNum(i.esperados, 1) + ' esperados · p ' + pEq(i.p) + '<br>fichas con p ≤ 0,05: <b>' + i.fichas_p05 + '</b> de ' + i.n + ' (esperadas ' + fmtNum(i.fichas_p05_esperadas, 1) + ')</div></div></div>';
    });
    var prop = o.items.filter(function (i) { return i.id === 'E_prop'; })[0], menor = o.items.filter(function (i) { return i.id === 'e_prop'; })[0];
    h += '</div><p class="mini-leyenda"><span class="sw sw-ac"></span> orden mayor · <span class="sw sw-ti"></span> orden menor</p>' +
      '<p class="nota">La forma de los grupos (pares del mismo tamaño) es donde el orden mayor da el z más alto del corpus. En proporciones pasa lo contrario' + (prop && menor ? ': el orden menor tiene z = ' + fmtNum(menor.z, 1) + ' frente a ' + fmtNum(prop.z, 1) + ' del mayor' : '') + '; lo reportamos tal cual. Las sumas entre grupos (E_total) quedan en p ' + pEq((o.items.filter(function (i) { return i.id === 'E_total'; })[0] || {}).p) + '.</p>' +
      '<p class="fuente">' + esc(o.fuente) + '</p>';
    el.innerHTML = h;
  }

  function pintarOrdenCat() {
    var o = datos.orden_categorias, el = $('ordencat');
    if (!o) { el.innerHTML = '<p class="vacio">Sin las salidas de try-11.</p>'; return; }
    var h = '<p class="lead">¿Las 6 unidades de una ficha siguen el orden de tamaños y sumas de Huánuco (canónico) más de lo esperado? Si fuera así, el orden invertido no debería dar lo mismo. Zonas con p ≤ 0,05 frente a las esperadas por el azar exacto.</p><div class="grupo-esc">';
    var mx = Math.max.apply(null, o.items.map(function (i) { return Math.max(i.real || 0, i.azar || 0); })) || 1;
    o.items.forEach(function (it) {
      h += '<div class="par"><div class="nombre">' + esc(it.etiqueta) + '<small>' + it.n + ' zonas evaluables</small></div><div>' +
        '<div class="pista" title="observadas"><div class="b' + (it.canonico ? ' acento' : '') + '" style="width:' + Math.max(0.6, it.real / mx * 100) + '%"></div></div>' +
        '<div class="pista" title="esperadas por azar"><div class="b azar" style="width:' + Math.max(0.6, it.azar / mx * 100) + '%"></div></div>' +
        '<div class="valores">Observadas <b>' + fmtNum(it.real, 0) + '</b> · esperadas <b>' + fmtNum(it.azar, 2) + '</b> · p ' + pEq(it.p) + '</div></div></div>';
    });
    var sc = o.items.filter(function (i) { return i.etiqueta === 'Sumas, orden canónico'; })[0], si = o.items.filter(function (i) { return i.etiqueta === 'Sumas, orden invertido'; })[0];
    h += '</div><p class="nota">Los tamaños no se apartan del azar en ningún sentido. ' + (sc && si ? 'Las sumas dan una señal pequeña en el sentido canónico (' + fmtNum(sc.real, 0) + ' zonas frente a ' + fmtNum(sc.azar, 2) + ', p ' + pEq(sc.p) + ') y ninguna en el invertido (' + fmtNum(si.real, 0) + ', p ' + pEq(si.p) + '): ' : '') + 'una pista para seguir, no una prueba. Se lee como contraste nominal.</p><p class="fuente">' + esc(o.fuente) + '</p>';
    el.innerHTML = h;
  }

  function pintarTop5() {
    var t = datos.top5, el = $('top5');
    if (!t) { el.innerHTML = ''; return; }
    var h = '<p class="lead">Los cinco primeros según una regla que <b>escribimos antes de ver los resultados</b> de los enfoques finales' + (t.regla ? ' (' + esc(t.regla) + ')' : '') + '. Se ordenan por familias de evidencia independientes, no por un p-valor, y siempre con lo que no coincidió. Son estructura compatible, nunca traducción.</p><div class="tarjetas top5">';
    t.filas.forEach(function (f) {
      var fam = function (et, ok, det) { return '<li class="' + (ok ? 'si' : 'no') + '"><span class="marca" aria-hidden="true">' + (ok ? '●' : '○') + '</span><span><b>' + et + '</b>' + (det ? '<small>' + esc(det) + '</small>' : '') + '</span></li>'; };
      var cav = [];
      if (f.robusto_r3 === false) cav.push('la señal no se mantiene sin las cuerdas rotas o con el nulo de orden mayor');
      if (f.frac_rotas == null) cav.push('sin datos de terminación de cuerdas'); else if (f.frac_rotas > 0) cav.push(fmtNum(f.frac_rotas * 100, 1) + ' % de las cuerdas rotas');
      if (f.advertencias && !(f.frac_rotas == null && /terminación/.test(f.advertencias))) cav.push(f.advertencias);
      if (!cav.length) cav.push('sin advertencias en la auditoría de try-12');
      h += '<article class="tarjeta"><div class="t5-cab"><span class="puesto">' + f.puesto + '</span><div><button type="button" class="qid" data-q="' + esc(f.id) + '">' + esc(f.id) + '</button>' +
        '<span class="prov">' + esc([f.alias, f.region, f.procedencia].filter(Boolean).join(' · ')) + '</span></div></div>' +
        '<ul class="fams">' + fam('Forma y orden', f.forma_orden.length > 0, f.forma_orden.join(' + ')) + fam('Contabilidad', f.contabilidad.length > 0, f.contabilidad.join(' + ')) +
        fam('Sumas del Khipu Field Guide', f.kfg_sumas != null && f.kfg_sumas > 0, f.kfg_sumas ? fmtInt(f.kfg_sumas) + ' sumas publicadas' : 'ninguna') + '</ul>' +
        '<p class="cav"><b>Lo que no coincide o falta:</b> ' + esc(cav.join('; ')) + '.</p>' +
        '<p><button type="button" class="btn sec ver" data-q="' + esc(f.id) + '">Ver en el explorador</button></p></article>';
    });
    h += '</div><p class="nota">Regla y cifras: ' + esc(t.regla_fuente) + ' y ' + esc(t.fuente) + ' (' + t.n_filas_csv + ' fichas puntuadas; aquí las 5 primeras). Un duplicado físico cuenta una vez.</p>';
    el.innerHTML = h;
    el.querySelectorAll('button[data-q]').forEach(function (b) { b.addEventListener('click', function () { irAlExplorador(b.getAttribute('data-q')); }); });
  }

  function pintarMentor() {
    var m = datos.mentor, el = $('mentor-tabla');
    if (!m) { el.innerHTML = '<p class="vacio">Sin las respuestas del mentor.</p>'; }
    else {
      el.innerHTML = '<div class="mentor">' + m.filas.map(function (f) {
        return '<article class="m-fila"><h4><span class="chip">' + esc(f.id) + '</span> ' + esc(f.tema) + '</h4>' +
          '<div class="m-col"><span class="m-et">El mentor dijo</span><p>«' + esc(f.respuesta) + '»</p></div>' +
          '<div class="m-col"><span class="m-et">Cómo lo usamos</span><p>' + esc(f.como) + '</p></div>' +
          '<div class="m-col res"><span class="m-et">Resultado</span><p>' + esc(f.resultado) + '</p></div></article>';
      }).join('') + '</div><p class="fuente">' + esc(m.fuente) + '</p>';
    }
    pintarLineaM();
  }

  function pintarLineaM() {
    var l = datos.linea_m, el = $('linea-m');
    if (!l) { el.innerHTML = ''; return; }
    var porForma = function (k) { return l.formas.filter(function (f) { return f.forma === k; })[0]; };
    var cifra = function (f) {
      if (f.forma === 'C') return '<b>' + f.n_fichas_finales + '</b><span>en el frente de Pareto</span>';
      if (f.forma === 'D') return '<b>' + f.n_fichas_finales + '</b><span>con q ≤ 0,10 (' + f.n_fichas_finales_cero + ' con cero verificado)</span>';
      return '<b>' + f.n_fichas_finales + '</b><span>fichas de ' + f.n_fichas_ranking + ' con forma</span>';
    };
    var a = porForma('A'), b = porForma('B'), d = porForma('D');
    var h = '<article class="tarjeta ancha"><span class="etq">try-4-m / try-5-m</span><h4>Mismas zonas, mismos criterios y controles; cambia cómo se decide</h4><div class="formas">';
    l.formas.forEach(function (f) {
      h += '<div class="forma' + (f.forma === l.elegida ? ' elegida' : '') + '"><span class="letra">' + esc(f.forma) + '</span><span class="fn">' + esc(f.nombre || '') + '</span><span class="fc">' + cifra(f) + '</span></div>';
    });
    h += '</div><p><b>Por qué D.</b></p><ul class="porque">' +
      '<li>Compara observados con esperados <b>exactos</b> de cada zona (Fisher de mid-p, Bonferroni por ficha, BH entre fichas), así que responde con números a «¿vale incluir porcentajes al azar?».</li>' +
      '<li>Detecta la referencia: QU1001 insertado entre las fichas evaluables queda con q = ' + (l.q_qu1001 != null ? fmtNum(l.q_qu1001, 3) : '—') + '.</li>' +
      '<li>No descarta todo por un solo paso (A y B dejan ' + (a ? a.n_fichas_finales : '—') + ' y ' + (b ? b.n_fichas_finales : '—') + ' fichas) ni necesita pesos (C). B además queda invalidada por M5.</li></ul>' +
      '<p class="nota">D no demuestra el formato completo de Huánuco: el orden exacto de las 6 unidades no supera al azar (sección 7), de acuerdo con quipus de ejecución de la costa.</p><p class="fuente">' + esc(l.fuente) + '</p></article>';
    el.innerHTML = h;
  }

  function irAlExplorador(qid) {
    $('explorador').scrollIntoView({ behavior: 'smooth', block: 'start' });
    $('buscar').value = qid;
    abrir(qid).catch(function () {});
  }

  /* ---------- arranque ---------- */
  function iniciar() {
    fetch('data/resultados.json').then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }).then(function (d) {
      datos = d;
      pintarCifras(); pintarControles(); pintarPotencia(); pintarEscalera(); pintarKfg(); pintarCero(); pintarOrdenMM(); pintarOrdenCat(); pintarTop5(); pintarMatriz(); pintarMentor();
      if (estado.qid) pintarEvidencia(estado.qid);
    }).catch(function (e) {
      $('cifras').innerHTML = '<li><span class="texto">No se pudo leer data/resultados.json (' + esc(e.message) + '). Sirve la carpeta web/ con un servidor estático (python3 -m http.server).</span></li>';
    });
    cargarHuanuco().then(function () {
      $('estado-modelo').textContent = 'Ficha QU1001 leída en vivo de hackatonquipu.com/recursos/huanuco. Los colores Ascher son aproximados.';
      pintarModelo();
      $('ejemplo-hnc').disabled = false;
    }).catch(function (e) {
      $('estado-modelo').textContent = 'No se pudo leer la ficha de Huánuco (' + e.message + ').';
    });
    $('depurado').addEventListener('change', pintarModelo);
    $('mas-filas').addEventListener('click', function () { matrizTodo = !matrizTodo; if (datos) pintarMatriz(); });
    $('cargar').addEventListener('click', function () { abrir($('buscar').value).catch(function () {}); });
    $('buscar').addEventListener('keydown', function (e) { if (e.key === 'Enter') abrir($('buscar').value).catch(function () {}); });
    $('buscar').addEventListener('change', function () { if (/^QU\d{4}$/i.test($('buscar').value.trim())) abrir($('buscar').value).catch(function () {}); });
    $('ficha').addEventListener('change', function () { abrir(estado.qid, Number($('ficha').value)).catch(function () {}); });
    $('reintentar').addEventListener('click', function () { cargarCorpus().catch(function () {}); });
    document.querySelectorAll('input[name="modo"]').forEach(function (r) {
      r.addEventListener('change', function () {
        estado.modo = r.value; estado.inicio = 0;
        if (estado.ficha) { prepararUnidades(); pintarExplorador(); $('resultado').innerHTML = ''; }
      });
    });
    $('inicio-u').addEventListener('change', function () { estado.inicio = Number($('inicio-u').value); pintarExplorador(); });
    $('probar').addEventListener('click', mostrarPrueba);
    $('mejor').addEventListener('click', todasVentanas);
    $('resultado').addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('button.fila-clic') : null;
      if (b) seleccionar(b.getAttribute('data-m'), Number(b.getAttribute('data-s')));
    });
    $('ejemplo-hnc').addEventListener('click', function () {
      abrir('QU1001').then(function () {
        var us = estado.unidades.color, s = -1;
        us.forEach(function (u, k) { if (s < 0 && u.oIni <= 7 && u.oFin >= 7) s = k; });
        if (s >= 0) seleccionar('color', Math.min(s, us.length - 6));
        $('prueba').scrollIntoView({ behavior: 'smooth', block: 'start' });
      }).catch(function () {});
    });
    $('ejemplo-hnc').disabled = false;
    // carga diferida del corpus: al acercarse al explorador
    var sec = $('explorador');
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (es) {
        if (es.some(function (x) { return x.isIntersecting; })) { io.disconnect(); cargarCorpus().catch(function () {}); }
      }, { rootMargin: '400px' });
      io.observe(sec);
    } else { cargarCorpus().catch(function () {}); }
    document.addEventListener('scroll', ocultarTip, { passive: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar); else iniciar();
})(typeof window !== 'undefined' ? window : globalThis);
