"""try-4-m: embudo de filtros sobre el corpus Open Quipu, en dos formas (A y B).

Consolida try-6 (método del equipo: grupos por espaciado -> tramos de color -> firma 2 + 4
una sola vez), try-1-m (variantes de forma V1-V4), try-2-m (composición y tipo de cuenta C7)
y try-3-m (orden, proporción y tonos como desempate). Las citas de cada paso están en README.md.

  FORMA A  (orden de importancia de Alejo Rojas: posición > valor > color)
    A1 posición   forma de 6 unidades que aparece UNA vez en la ficha (V1 2+4, V2 6 grupos por
                  espacio, V3 alternancia de 2 colores en 1-2 grupos, V4 seriación)
    A2 valor      composición de la zona (par, 2:1, 10:1, serie de 3), medida contra todos los
                  tramos del mismo largo del corpus (sin barajar) + tipo de cuenta DE LA ZONA
                  (unidad propia con binomial y Bonferroni, o repartos)
    A3 color      las 6 unidades alternan exactamente 2 colores (cualesquiera)

  FORMA B  (tipo de cuenta primero)
    B0 tipo       la FICHA entera es una asignación (unidad propia o repartos; C7 recalculado)
    B1 posición, B2 composición, B3 color: los mismos pasos de A, solo dentro de las asignaciones

  Sin barajados de orden ni de grupos. La única cifra de azar de composición sale de comparar la
  zona con todos los tramos contiguos del mismo largo del corpus (el orden se conserva).
  El cierre 500/500 se calcula solo como columna informativa y no entra en ningún paso.

Uso (desde la raíz del repo):  python try-4-m/embudo.py
Lee data/medium/quipus.sqlite, data/huanuco/ y las salidas de try-6, try-1-m, try-2-m y try-3-m.
Escribe en try-4-m/out/.
"""
import math
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True          # no dejar __pycache__ en las carpetas de otros intentos

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
DATA = REPO / "data"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)
for t in ("try-1-m", "try-2-m", "try-3-m", "try-6"):
    sys.path.insert(0, str(REPO / t))

# Funciones reutilizadas (no se copian: se importan de cada intento)
import filtro as t1m                       # try-1-m: variantes V1-V4, grupos, tramos, dibujo, QU1001
import c7_calculados as c7                 # try-2-m: binomial de la unidad propia y repartos T/k
from composicion import c6_cierre          # try-2-m: cierre 500/500 (solo informativo)
import filtro_final as t3m                 # try-3-m: luminosidad Ascher y similitud de proporciones

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ------------------------------------------------------------------ parámetros
# Cada uno indica de dónde sale. "EQUIPO" = supuesto del equipo, con barrido en sensibilidad.csv.
BASE = {
    "variantes": ("V1_2+4", "V2_espacio", "V3_alterna", "V4_serie"),  # try-1-m, cada una con cita
    "intrusas": 3,            # EQUIPO (try-1-m): cuerdas sueltas que V2/V4 pueden saltar
    "unicidad": "variante",   # QU1001: la forma aparece 1 vez (regla de try-6)
    "min_val": 10,            # EQUIPO (try-2-m): las relaciones se miden entre valores >= 10
    "comp": "huanuco",        # QU1001: la zona debe ser tan rara como la zona local de QU1001
    "alfa": 0.001,            # EQUIPO (try-2-m): nivel tras Bonferroni (x 999 unidades)
    "decimales": True,        # unidades 10/100/1000 permitidas (Urton y Brezine 2007 p. 371)
    "min_reparto": 100,       # EQUIPO (try-2-m)
    "min_repartos": 2,        # EQUIPO (try-2-m)
    "color": "exacta",        # Alejo: "dos series de tres, alternando dos colores"
}
N_UNIDADES = c7.N_UNIDADES         # 999 unidades candidatas (2..1000), como en try-2-m
LARGO_ZONA_QU1001 = 15             # cuerdas 7-21 de QU1001 (G3+G4, las 6 categorías locales)
PURUCHUCO = {"QU0287": "UR063 (nivel I)", "QU0297": "UR073 (nivel I, roto)",
             "QU0288": "UR064 (nivel II)", "QU0292": "UR068 (nivel II)",
             "QU0290": "UR066 (nivel III)", "QU0291": "UR067 (nivel III)"}
CONTROLES = {**PURUCHUCO, "QU0131": "UR1120/AS120 (suma interna publicada)"}
PASA, FALLA, NOEV = "pasa", "falla", "no evaluable"


# ------------------------------------------------------------------ procedencia
SIERRA = ("leymebamba", "cuzco")
DESCONOCIDA = ("peru", "aankoop", "donation")
OTRA = ("quillagua", "mollepampa", "cerro solar")


def region(p):
    """Clasificación aproximada del texto de `provenance` (no es un dato del OKR)."""
    if p is None or (isinstance(p, float) and np.isnan(p)) or not str(p).strip():
        return "desconocida"
    s = str(p).lower().strip()
    if any(k in s for k in SIERRA):
        return "sierra"
    if s in DESCONOCIDA or s.startswith("donation") or s == "aankoop":
        return "desconocida"
    if any(k in s for k in OTRA):
        return "otra (sin verificar)"
    return "costa"


# ------------------------------------------------------------------ carga
def cargar():
    con = sqlite3.connect(DATA / "medium" / "quipus.sqlite")
    corpus = pd.read_sql(t1m.SQL, con)
    corpus = corpus[corpus.quipu_id != "QU1001"]          # QU1001 nunca compite
    meta = pd.read_sql("SELECT quipu_id, alias, museum, provenance FROM quipu", con).set_index("quipu_id")
    fichas = {}
    for (q, ri), g in corpus.groupby(["quipu_id", "record_index"], sort=False):
        v = g.total_value.to_numpy(float)
        c = g.color_pattern.fillna("").to_numpy()
        b = t1m.grupos(g.okr_group_id.fillna(-1).to_numpy())
        sp = g.groupby(g.okr_group_id.fillna(-1), sort=False).group_spacing_cm.first().to_numpy(float)
        if len(sp) != len(b):                              # igual que try-1-m
            sp = np.array([g.group_spacing_cm.iloc[a] for a, _ in b], float)
        p = meta.provenance.get(q)
        fichas[(q, int(ri))] = {"v": v, "c": c, "b": b, "sp": sp, "alias": meta.alias.get(q),
                                "museo": meta.museum.get(q), "procedencia": p, "region": region(p)}
    hv, hc, hb, hsp = t1m.ficha_huanuco()
    huanuco = {"v": hv, "c": hc, "b": hb, "sp": hsp, "alias": "Huánuco (reconstrucción)",
               "museo": "", "procedencia": "Huánuco 1549 (sierra)", "region": "sierra"}
    return fichas, huanuco


# ------------------------------------------------------------------ paso posición
def zonas_forma(f, P):
    """Zonas de 6 unidades de una ficha. try-1-m las detecta; aquí se aplica la regla de unicidad."""
    t1m.MAX_INTRUSAS = P["intrusas"]
    out = []
    for nombre in P["variantes"]:
        hs = t1m.VARIANTES[nombre](f["v"], f["c"], f["b"], f["sp"])
        firmas = [h["firma"] for h in hs]
        for h in hs:
            if P["unicidad"] == "variante":
                unica = len(hs) == 1                     # try-6: la forma aparece exactamente 1 vez
            elif P["unicidad"] == "firma":
                unica = firmas.count(h["firma"]) == 1    # try-1-m: solo se descarta la misma firma
            else:
                unica = True
            if unica:
                out.append({**h, "variante": nombre, "n_en_ficha": len(hs)})
    t1m.MAX_INTRUSAS = BASE["intrusas"]
    return out


# ------------------------------------------------------------------ paso composición
def indicadores(v, mv):
    """Relaciones del documento de 1549 entre cuerdas vecinas (valores conocidos >= mv):
    par igual, 2:1, 10:1 (pares) y serie de 3 iguales (tríos)."""
    if len(v) < 2:
        z = np.zeros(0, bool)
        return z, z, z, z
    a, b = v[:-1], v[1:]
    ok = ~np.isnan(a) & ~np.isnan(b)
    ok[ok] &= np.minimum(a[ok], b[ok]) >= mv
    with np.errstate(invalid="ignore"):
        eq = ok & (a == b)
        r2 = ok & ((a == 2 * b) | (b == 2 * a))
        r10 = ok & ((a == 10 * b) | (b == 10 * a))
    s3 = eq[:-1] & eq[1:] if len(eq) > 1 else np.zeros(0, bool)
    return eq, r2, r10, s3


TIPOS = ("par", "2:1", "10:1", "serie3")


def tipos_en(v, mv):
    eq, r2, r10, s3 = indicadores(v, mv)
    pres = [eq.any(), r2.any(), r10.any(), s3.any()]
    return [t for t, x in zip(TIPOS, pres) if x]


def nulo_ventanas(fichas, mv, largos):
    """Para cada largo L: cuántos tramos contiguos de L cuerdas del corpus tienen 0..4 tipos de
    relación. Es la tasa base de composición SIN barajar: el orden de cada ficha se conserva."""
    ind = []
    for f in fichas.values():
        eq, r2, r10, s3 = indicadores(f["v"], mv)
        cs = [np.concatenate([[0], np.cumsum(x)]) for x in (eq, r2, r10, s3)]
        ind.append((len(f["v"]), cs))
    dist = {}
    for L in sorted(set(largos)):
        h = np.zeros(5, int)
        for n, (ce, c2, c10, c3) in ind:
            if n < L or L < 2:
                continue
            s = np.arange(n - L + 1)
            x = ((ce[s + L - 1] - ce[s]) > 0).astype(int) + ((c2[s + L - 1] - c2[s]) > 0) \
                + ((c10[s + L - 1] - c10[s]) > 0)
            if L >= 3:
                x = x + ((c3[s + L - 2] - c3[s]) > 0)
            h += np.bincount(x, minlength=5)
        dist[L] = h
    return dist


def p_ventana(dist, L, x):
    h = dist.get(L)
    if h is None or h.sum() == 0:
        return np.nan
    return float(h[x:].sum() / h.sum())


# ------------------------------------------------------------------ paso tipo de cuenta
_CACHE_U = {}


def unidades(s):
    """Unidad dominante de try-2-m (c7.unidad_dominante, misma regla de desempate), calculada a la
    vez con y sin las potencias de 10 (para el barrido «una unidad 10 es solo redondeo»)."""
    if s in _CACHE_U:
        return _CACHE_U[s]
    k = np.array(s)
    best, best_nd = (1, 0.0, 1.0), (1, 0.0, 1.0)
    for u in range(2, min(int(k.max()), c7.MAX_U) + 1):
        x = int((k % u == 0).sum())
        if x < 3:
            continue
        p = c7.cola_binomial(len(k), x, 1 / u)
        if p < best[2] or (p == best[2] and u > best[0]):
            best = (u, x / len(k), p)
        if u not in (10, 100, 1000) and (p < best_nd[2] or (p == best_nd[2] and u > best_nd[0])):
            best_nd = (u, x / len(k), p)
    _CACHE_U[s] = (best, best_nd)
    return _CACHE_U[s]


def tipo_cuenta(vals, P):
    """C7 de try-2-m con parámetros explícitos. Devuelve estado (pasa = asignación)."""
    k = vals[~np.isnan(vals)]
    k = k[k >= c7.MIN_VAL].astype(int)
    if len(k) < 4:
        return {"estado": NOEV, "tipo": "no evaluable", "u": np.nan, "cob": np.nan, "p": np.nan,
                "repartos": ""}
    s = tuple(sorted(set(k.tolist())))
    pares = [(a, a + 1) for a in s if a >= P["min_reparto"] and a + 1 in s]
    hits = sorted({c7.REPARTOS[p] for p in pares if p in c7.REPARTOS},
                  key=lambda t: int(t.split("/")[0]) / int(t.split("/")[1]))
    rep = len(hits) >= P["min_repartos"] and len(hits) >= 0.5 * len(pares) and len(hits) > 0
    best, best_nd = unidades(s)
    u, cob, p = best if P["decimales"] else best_nd
    if rep:
        tipo = "asignación (repartos)"
    elif p * N_UNIDADES < P["alfa"]:
        tipo = "asignación (unidad propia)"
    else:
        tipo = "sin unidad (posible ejecución)"
    return {"estado": PASA if tipo.startswith("asignación") else FALLA, "tipo": tipo, "u": u,
            "cob": round(cob, 3), "p": p, "repartos": ";".join(hits[:6])}


# ------------------------------------------------------------------ paso color
def dominantes(c, partes):
    dom = []
    for s, e in partes:
        cs = list(c[s:e])
        if any(x == "" for x in cs):
            return None
        dom.append(Counter(cs).most_common(1)[0][0])
    return dom


def color_paso(c, partes, variante, P):
    dom = dominantes(c, partes)
    if dom is None:
        return NOEV, ""
    alterna = len(dom) == 6 and len(set(dom)) == 2 and all(dom[i] == dom[i % 2] for i in range(6))
    ok = alterna
    if P["color"] == "sin_color_V2" and variante == "V2_espacio":
        ok = True                                  # Alejo: "si no hay colores también se entiende"
    elif P["color"] == "economia":
        ok = len(set(dom)) <= 2                    # mínimo de colores, sin exigir alternancia
    return (PASA if ok else FALLA), " ".join(dom)


# ------------------------------------------------------------------ informativos y desempates
def luz_unidades(c, partes):
    out = []
    for s, e in partes:
        xs = [t3m.luz(x) for x in c[s:e]]
        out.append(np.nan if not xs or np.isnan(xs).all() else float(np.nanmean(xs)))
    return np.array(out)


def contraste(sp, grupos_idx):
    """¿El hueco antes de la zona es mayor que todos los huecos internos? (informativo)"""
    g0, g1 = grupos_idx[0], grupos_idx[-1]
    if g0 == 0:
        return "sin grupo previo"
    antes, internos = sp[g0 - 1], sp[g0:g1]
    if np.isnan(antes) or np.isnan(internos).any():
        return NOEV
    return "sí" if (len(internos) == 0 or antes > internos.max()) else "no"


def suma_posicional(v, b):
    """Informativo: en un tramo de >= 3 grupos seguidos del mismo tamaño, ¿un grupo es la suma,
    posición por posición, de los demás? (QU0131, Urton 2025 pp. 68-70). Devuelve la mejor."""
    mejor, i = "", 0
    while i < len(b):
        m, j = b[i][1] - b[i][0], i
        while j < len(b) and b[j][1] - b[j][0] == m:
            j += 1
        if j - i >= 3 and m >= 2 and j - i <= 8:
            G = [v[b[k][0]:b[k][1]] for k in range(i, j)]
            for t in range(len(G)):
                S = np.sum([G[k] for k in range(len(G)) if k != t], axis=0)
                ok = ~np.isnan(S) & ~np.isnan(G[t])
                if ok.sum() < 2:
                    continue
                ex = int((S[ok] == G[t][ok]).sum())
                ap = int((np.abs(S[ok] - G[t][ok]) <= np.maximum(1, 0.01 * np.maximum(S[ok], G[t][ok]))).sum())
                txt = f"G{i + t + 1} = suma de G{i + 1}-G{j} sin él: {ex} exactas, {ap} aprox. de {int(ok.sum())}"
                if ap >= 2 and (not mejor or ap > int(re.search(r"(\d+) aprox", mejor).group(1))):
                    mejor = txt
        i = max(j, i + 1)
    return mejor


def fmt_vals(v, partes):
    return " | ".join(" ".join("?" if np.isnan(x) else str(int(x)) for x in v[s:e]) for s, e in partes)


# ------------------------------------------------------------------ evaluación de una ficha
def evaluar_ficha(key, f, P, ctx, depurar=None):
    """Una fila por zona única. depurar=(a, e): para QU1001 el tipo de ficha usa solo G1-G4."""
    v, c, b, sp = f["v"], f["c"], f["b"], f["sp"]
    vt = v[depurar[0]:depurar[1]] if depurar else v
    tf = tipo_cuenta(vt, P)
    filas = []
    for h in zonas_forma(f, P):
        partes = h["partes"]
        a0, e0 = partes[0][0], partes[-1][1]
        z = v[a0:e0]
        L, ts = e0 - a0, tipos_en(z, P["min_val"])
        pz = p_ventana(ctx["dist"], L, len(ts))
        if L < 2 or not (~np.isnan(z)).any():
            ce = NOEV
        else:
            if P["comp"] == "huanuco":
                ok = len(ts) > 0 and pz <= ctx["umbral"] * (1 + 1e-12)
            else:
                ok = len(ts) >= int(P["comp"])
            ce = PASA if ok else (NOEV if np.isnan(z).any() else FALLA)
        tz = tipo_cuenta(z, P)
        col, dom = color_paso(c, partes, h["variante"], P)
        tam = [e - s for s, e in partes]
        sums = [z_.sum() if not np.isnan(z_).any() else np.nan for z_ in (v[s:e] for s, e in partes)]
        orden = max(t3m.sim(tam, r) for r in t3m.TAM_REF.values())
        prop = (np.nan if any(np.isnan(x) for x in sums)
                else max(t3m.sim(sums, r) for r in t3m.SUM_REF.values()))
        L_ = luz_unidades(c, partes)
        r = (np.nan if np.isnan(L_).any() or np.std(L_) == 0 or ctx.get("luz") is None
             else float(np.corrcoef(L_, ctx["luz"])[0, 1]))
        grupos_idx = h["grupos"]
        filas.append({
            "quipu_id": key[0], "record_index": key[1], "alias": f["alias"], "museo": f["museo"],
            "procedencia": f["procedencia"], "region": f["region"], "n_cuerdas": len(v),
            "variante": h["variante"], "veces_variante_en_ficha": h["n_en_ficha"],
            "grupos": "+".join(f"G{g + 1}" for g in grupos_idx), "cuerdas": f"{a0 + 1}-{e0}",
            "largo_zona": L, "tamaños": "-".join(map(str, tam)), "valores": fmt_vals(v, partes),
            "faltantes_zona": int(np.isnan(z).sum()), "intrusas": h["intrusas"],
            "tamaños_iguales": len(set(tam)) == 1,
            "s_forma": PASA,
            "comp_tipos": "+".join(ts), "comp_n_tipos": len(ts), "comp_p_azar": pz,
            "comp_p_bonferroni": min(1.0, pz * ctx["n_zonas"]) if not np.isnan(pz) else np.nan,
            "s_comp": ce,
            "tipo_zona": tz["tipo"], "unidad_zona": tz["u"], "p_unidad_zona": tz["p"],
            "repartos_zona": tz["repartos"], "s_tipo_zona": tz["estado"],
            "tipo_ficha": tf["tipo"], "unidad_ficha": tf["u"], "cobertura_unidad_ficha": tf["cob"],
            "p_unidad_ficha": tf["p"], "repartos_ficha": tf["repartos"], "s_tipo_ficha": tf["estado"],
            "colores_unidades": dom, "s_color": col,
            "orden_sim_4-2-1-4-1-3": round(orden, 3),
            "sumas_unidades": " ".join("?" if np.isnan(x) else str(int(x)) for x in sums),
            "proporcion_sim": round(prop, 3) if not np.isnan(prop) else np.nan,
            "tonos_r": round(r, 3) if not np.isnan(r) else np.nan,
            "contraste_previo_info": contraste(sp, grupos_idx),
            "cierre_500_500_info": c6_cierre(v),
            "_h": h,
        })
    return filas, tf


# ------------------------------------------------------------------ embudos
PASOS = {
    "A": [("A1 posición: forma de 6 unidades, una vez", "s_forma"),
          ("A2a valor: composición de la zona", "s_comp"),
          ("A2b valor: tipo de cuenta de la ZONA = asignación", "s_tipo_zona"),
          ("A3 color: alternancia exacta de 2 colores", "s_color")],
    "B": [("B0 tipo de cuenta de la FICHA = asignación", "s_tipo_ficha"),
          ("B1 posición: forma de 6 unidades, una vez", "s_forma"),
          ("B2 valor: composición de la zona", "s_comp"),
          ("B3 color: alternancia exacta de 2 colores", "s_color")],
    "A_ficha": [("A1 posición", "s_forma"), ("A2a composición", "s_comp"),
                ("A2b tipo de cuenta de la FICHA", "s_tipo_ficha"), ("A3 color", "s_color")],
}


def alcance(z, pasos):
    """Número de pasos consecutivos que supera una zona y estado del primero que no supera."""
    for i, (_, col) in enumerate(pasos):
        if z[col] != PASA:
            return i, z[col]
    return len(pasos), PASA


def embudo(Z, tipos_ficha, n_fichas, forma):
    """Cuenta fichas por paso. Una ficha avanza si ALGUNA de sus zonas supera todos los pasos
    hasta ahí. En B, el paso 0 es de ficha: cuenta también las fichas sin zona."""
    pasos = PASOS[forma]
    mejor = {}
    for _, z in Z.iterrows():
        k = (z.quipu_id, z.record_index)
        a = alcance(z, pasos)
        if k not in mejor or a[0] > mejor[k][0]:
            mejor[k] = a
    filas, entran = [], n_fichas
    for i, (nombre, col) in enumerate(pasos):
        if col == "s_tipo_ficha" and i == 0:
            pasan = sum(1 for t in tipos_ficha.values() if t == PASA)
            noev = sum(1 for t in tipos_ficha.values() if t == NOEV)
        else:
            pasan = sum(1 for a in mejor.values() if a[0] >= i + 1)
            noev = sum(1 for a in mejor.values() if a[0] == i and a[1] == NOEV)
        filas.append({"forma": forma, "paso": nombre, "entran": entran, "pasan": pasan,
                      "no_evaluables": noev, "fallan": entran - pasan - noev})
        entran = pasan
    return pd.DataFrame(filas), mejor


def correr(fichas, huanuco, P, con_dist=None):
    """Corre todo con los parámetros P. Devuelve zonas, tipos de ficha, embudos y QU1001."""
    ctx = {"n_zonas": 1, "luz": None}
    hz = zonas_forma(huanuco, P)
    hzona = [h for h in hz if h["grupos"] == [2, 3]]
    ctx["luz"] = luz_unidades(huanuco["c"], hzona[0]["partes"]) if hzona else None
    # largos necesarios para el nulo de ventanas
    largos = {LARGO_ZONA_QU1001}
    zs = {k: zonas_forma(f, P) for k, f in fichas.items()}
    for hs in zs.values():
        largos |= {h["partes"][-1][1] - h["partes"][0][0] for h in hs}
    dist = con_dist if con_dist is not None else nulo_ventanas(fichas, P["min_val"], largos)
    faltan = largos - set(dist)
    if faltan:
        dist = {**dist, **nulo_ventanas(fichas, P["min_val"], faltan)}
    ctx["dist"] = dist
    x_h = len(tipos_en(huanuco["v"][6:21], P["min_val"]))
    ctx["umbral"] = p_ventana(dist, LARGO_ZONA_QU1001, x_h)
    ctx["n_zonas"] = max(1, sum(len(h) for h in zs.values()))
    filas, tipos = [], {}
    for k, f in fichas.items():
        fz, tf = evaluar_ficha(k, f, P, ctx)
        filas += fz
        tipos[k] = tf["estado"]
    Z = pd.DataFrame(filas)
    hfilas, htf = evaluar_ficha(("QU1001", 1), huanuco, P, ctx, depurar=(0, 21))
    H = pd.DataFrame(hfilas)
    emb = {}
    for forma in ("A", "B", "A_ficha"):
        e, mejor = embudo(Z, tipos, len(fichas), forma)
        emb[forma] = (e, mejor)
    return {"Z": Z, "tipos": tipos, "emb": emb, "H": H, "ctx": ctx, "dist": dist, "htf": htf}


def pasos_ficha(res, forma, k):
    """Pasos consecutivos que supera la ficha k en la forma dada, y estado donde se detiene."""
    _, mejor = res["emb"][forma]
    if k in mejor:
        return mejor[k]
    if forma == "B":                                   # sin zona única: solo cuenta B0
        t = res["tipos"].get(k)
        return (1, "sin forma única") if t == PASA else (0, t)
    return (0, "sin forma única")


def final_set(res, forma):
    _, mejor = res["emb"][forma]
    return {k for k, a in mejor.items() if a[0] >= len(PASOS[forma])}


def qu1001_pasa(res, forma):
    H = res["H"]
    if H.empty:
        return False
    return any(alcance(z, PASOS[forma])[0] == len(PASOS[forma]) for _, z in H.iterrows())


# ------------------------------------------------------------------ estadística sin barajar
def hiper_cola(N, K, n, k):
    """P(X >= k), X hipergeométrica: N fichas, K con el rasgo 1, n con el rasgo 2."""
    tot = math.comb(N, n)
    return float(sum(math.comb(K, i) * math.comb(N - K, n - i) for i in range(k, min(K, n) + 1)) / tot)


def binom_cola(n, k, q):
    return float(sum(math.comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(k, n + 1)))


def tasas_base(fichas, res, P):
    """Cada paso medido por separado en TODA ficha (no solo en las que pasaron el anterior)."""
    dist, umbral, mv = res["dist"], res["ctx"]["umbral"], P["min_val"]
    Z = res["Z"]
    forma = set(zip(Z.quipu_id, Z.record_index))
    alterna = set(zip(Z[Z.s_color == PASA].quipu_id, Z[Z.s_color == PASA].record_index))
    rows = []
    for k, f in fichas.items():
        v = f["v"]
        L = min(LARGO_ZONA_QU1001, len(v))
        eq, r2, r10, s3 = indicadores(v, mv)
        ev = (~np.isnan(v)).sum() >= 2
        comp = False
        if ev and L >= 2:
            cs = [np.concatenate([[0], np.cumsum(x)]) for x in (eq, r2, r10, s3)]
            for s in range(len(v) - L + 1):
                x = sum(int(cs[j][s + L - 1] - cs[j][s] > 0) for j in range(3))
                if L >= 3:
                    x += int(cs[3][s + L - 2] - cs[3][s] > 0)
                if x > 0 and p_ventana(dist, L, x) <= umbral * (1 + 1e-12):
                    comp = True
                    break
        rows.append({"quipu_id": k[0], "record_index": k[1], "F_forma": k in forma,
                     "C_composicion": comp if ev else np.nan,
                     "T_asignacion": {PASA: True, FALLA: False}.get(res["tipos"][k], np.nan),
                     "K_alterna_2_colores": k in alterna})
    return pd.DataFrame(rows)


def pruebas_independencia(T):
    """Hipergeométrica por pares y binomial conjunta, con el MISMO denominador (fichas evaluables
    en los cuatro rasgos)."""
    ev = T.dropna(subset=["C_composicion", "T_asignacion"]).copy()
    for c in ("C_composicion", "T_asignacion"):
        ev[c] = ev[c].astype(bool)
    N = len(ev)
    cols = ["F_forma", "C_composicion", "T_asignacion", "K_alterna_2_colores"]
    filas = []
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            a, b = ev[cols[i]], ev[cols[j]]
            K, n, k = int(a.sum()), int(b.sum()), int((a & b).sum())
            filas.append({"prueba": f"{cols[i]} y {cols[j]}", "N": N, "con_rasgo_1": K, "con_rasgo_2": n,
                          "ambos_observado": k, "ambos_esperado_azar": round(K * n / N, 3),
                          "p_hipergeometrica_cola_sup": hiper_cola(N, K, n, k) if N else np.nan,
                          "nota": ("no informativa: V3 define a la vez forma y alternancia"
                                   if {cols[i], cols[j]} == {"F_forma", "K_alterna_2_colores"} else "")})
    for grupo in (cols[:3], cols):
        q = float(np.prod([ev[c].mean() for c in grupo]))
        k = int(ev[grupo].all(axis=1).sum())
        filas.append({"prueba": " y ".join(grupo) + " (conjunta)", "N": N,
                      "ambos_observado": k, "ambos_esperado_azar": round(N * q, 4),
                      "p_hipergeometrica_cola_sup": binom_cola(N, k, q),
                      "nota": "binomial con q = producto de las tasas base (independencia)"})
    tasas = {c: (int(ev[c].sum()), N) for c in cols}
    return pd.DataFrame(filas), tasas


# ------------------------------------------------------------------ comparación con otros intentos
def leer_csv(p):
    return pd.read_csv(p, encoding="utf-8-sig") if p.exists() else pd.DataFrame()


def comparar(res, fichas):
    """Lee los candidatos de las salidas de los otros intentos (no se copian a mano) y dice hasta
    qué paso llega cada uno en A y en B."""
    t6 = leer_csv(REPO / "try-6/out/hallazgos.csv")
    t1 = leer_csv(REPO / "try-1-m/out/hallazgos.csv")
    t2 = leer_csv(REPO / "try-2-m/out/puntajes_c7.csv")
    t3 = leer_csv(REPO / "try-3-m/out/filtro_final.csv")
    fuentes = []
    if not t6.empty:
        s = t6[t6.seleccionado.astype(str).str.lower() == "true"]
        fuentes += [("try-6 (2+4 una vez)", q, int(r)) for q, r in zip(s.quipu_id, s.record_index)]
    if not t1.empty:
        s = t1[(t1.quipu_id != "QU1001") & (~t1.duplicado.astype(bool)) & (t1.faltantes == 0)
               & (~t1.tamaños_iguales.astype(bool))]
        fuentes += [("try-1-m (candidatos sin duplicado ni faltantes)", q, int(r))
                    for q, r in zip(s.quipu_id, s.record_index)]
    if not t2.empty:
        s = t2[t2.criterios_cumplidos >= 2]
        fuentes += [("try-2-m (2+ criterios de composición)", q, int(r))
                    for q, r in zip(s.quipu_id, s.record_index)]
    if not t3.empty:
        s = t3[(~t3.control.astype(bool)) & (t3.pasos_evaluados == 4) & (~t3.valores_chicos.astype(bool))]
        fuentes += [("try-3-m (4 pasos evaluados, escala útil)", q, 1) for q in s.quipu_id]
    filas = []
    for fuente, q, ri in dict.fromkeys(fuentes):
        k = (q, ri)
        aA = pasos_ficha(res, "A", k)
        aB = pasos_ficha(res, "B", k)
        filas.append({"fuente": fuente, "quipu_id": q, "record_index": ri,
                      "procedencia": fichas[k]["procedencia"] if k in fichas else "",
                      "region": fichas[k]["region"] if k in fichas else "",
                      "pasos_A_superados": aA[0], "A_cae_en": caida("A", aA[0], aA[1]),
                      "tipo_ficha": res["tipos"].get(k, ""),
                      "pasos_B_superados": aB[0], "B_cae_en": caida("B", aB[0], aB[1])})
    return pd.DataFrame(filas)


def caida(forma, n, estado):
    pasos = PASOS[forma]
    if n >= len(pasos):
        return "supera todo"
    if estado == "sin forma única":
        return pasos[n][0] + " (sin forma única)"
    return f"{pasos[n][0]} ({estado})"


# ------------------------------------------------------------------ dibujo
def diagrama(titulo, f, h, extra=""):
    t = t1m.diagrama(titulo, f["v"], f["c"], f["b"], h)
    gr = "  ".join(f"G{g + 1} (c{f['b'][g][0] + 1}-{f['b'][g][1]})" for g in h["grupos"])
    lin = t.split("\n")
    return "\n".join([lin[0], "grupos: " + gr + ("   " + extra if extra else "")] + lin[1:])


def figura(emb, ruta):
    eA, eB = emb["A"][0], emb["B"][0]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharex=True)
    for ax, e, col, nom in ((axes[0], eA, "#257de0", "Forma A: posición > valor > color"),
                            (axes[1], eB, "#f47230", "Forma B: tipo de cuenta primero")):
        etiquetas = [f"Corpus ({int(e.entran.iloc[0])} fichas)"] + [p if len(p) <= 46 else p[:45] + "…"
                                                                  for p in e.paso]
        vals = [int(e.entran.iloc[0])] + e.pasan.tolist()
        y = np.arange(len(vals))[::-1]
        ax.barh(y, vals, color=col, height=0.6)
        for yi, v in zip(y, vals):
            ax.text(v + 6, yi, str(v), va="center", fontsize=10, color="#222222")
        ax.set_yticks(y)
        ax.set_yticklabels(etiquetas, fontsize=8.5)
        ax.set_title(nom, fontsize=11, loc="left")
        ax.set_xlim(0, 680)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="x", color="#e6e6e6", linewidth=0.8)
        ax.set_axisbelow(True)
        ax.set_xlabel("fichas que siguen en el embudo")
    fig.suptitle("Embudos de try-4-m (filtro duro en cada paso; QU1001 pasa todos)", fontsize=12, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(ruta, dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------ main
def main():
    fichas, huanuco = cargar()
    P = dict(BASE)
    res = correr(fichas, huanuco, P)
    Z, H = res["Z"], res["H"]

    # --- comprobaciones de consistencia con los intentos que se reutilizan
    chk = []
    t6 = leer_csv(REPO / "try-6/out/hallazgos.csv")
    v1 = set(zip(Z[Z.variante == "V1_2+4"].quipu_id, Z[Z.variante == "V1_2+4"].record_index))
    if not t6.empty:
        s6 = set(zip(t6[t6.seleccionado.astype(str).str.lower() == "true"].quipu_id,
                     t6[t6.seleccionado.astype(str).str.lower() == "true"].record_index))
        chk.append({"comprobacion": "V1 una vez = seleccionados de try-6", "resultado": v1 == s6,
                    "detalle": f"{len(v1)} vs {len(s6)}"})
    c7o = leer_csv(REPO / "try-2-m/out/c7_corpus.csv")
    if not c7o.empty:
        m = c7o[~c7o.control.astype(bool)].set_index(["quipu_id", "record_index"]).tipo
        dif = sum(1 for k, t in m.items() if {"pasa": None}.get(res["tipos"].get(k)) is None and
                  ((t.startswith("asignación")) != (res["tipos"].get(k) == PASA)))
        chk.append({"comprobacion": "tipo de ficha = C7 de try-2-m (mismos parámetros)",
                    "resultado": dif == 0, "detalle": f"{dif} fichas distintas de {len(m)}"})
    chk.append({"comprobacion": "QU1001 supera los 4 pasos de A", "resultado": qu1001_pasa(res, "A"), "detalle": ""})
    chk.append({"comprobacion": "QU1001 supera los 4 pasos de B", "resultado": qu1001_pasa(res, "B"), "detalle": ""})
    fa, fb, faf = final_set(res, "A"), final_set(res, "B"), final_set(res, "A_ficha")
    chk.append({"comprobacion": "A con el tipo medido en la ficha = B (los filtros duros conmutan)",
                "resultado": faf == fb, "detalle": f"A_ficha {sorted(faf)} / B {sorted(fb)}"})
    chk.append({"comprobacion": "ningún paso usa el cierre 500/500",
                "resultado": all("cierre" not in c for _, c in sum(PASOS.values(), [])), "detalle":
                "cierre_500_500_info es solo una columna"})
    pd.DataFrame(chk).to_csv(OUT / "comprobaciones.csv", index=False, encoding="utf-8-sig")

    # --- embudos
    E = pd.concat([res["emb"][f][0] for f in ("A", "B", "A_ficha")], ignore_index=True)
    E["QU1001_pasa_este_paso"] = [any(alcance(z, PASOS[f])[0] >= i + 1 for _, z in H.iterrows())
                                  for f in ("A", "B", "A_ficha") for i in range(len(PASOS[f]))]
    T = tasas_base(fichas, res, P)
    tasa_col = {"s_forma": "F_forma", "s_comp": "C_composicion", "s_tipo_ficha": "T_asignacion",
                "s_color": "K_alterna_2_colores", "s_tipo_zona": None}
    tasas = []
    for f in ("A", "B", "A_ficha"):
        for _, col in PASOS[f]:
            c = tasa_col[col]
            if c is None:
                tasas.append("solo existe dentro de una zona")
            else:
                x = T[c].dropna()
                tasas.append(f"{int(x.astype(bool).sum())}/{len(x)} = {x.astype(bool).mean():.3f}")
    E["tasa_base_ficha_por_separado"] = tasas
    E.to_csv(OUT / "embudo.csv", index=False, encoding="utf-8-sig")
    figura(res["emb"], OUT / "embudo.png")

    # --- independencia (cifra de azar sin barajar)
    I, _ = pruebas_independencia(T)
    I.to_csv(OUT / "independencia.csv", index=False, encoding="utf-8-sig")
    T.to_csv(OUT / "tasas_base_fichas.csv", index=False, encoding="utf-8-sig")

    # --- nulo de composición (tramos del mismo largo)
    dist = res["dist"]
    nul = [{"largo": L, "tramos": int(h.sum()), **{f"p(>= {x} tipos)": round(float(h[x:].sum() / h.sum()), 5)
                                                   for x in range(1, 5)}}
           for L, h in sorted(dist.items()) if h.sum()]
    pd.DataFrame(nul).to_csv(OUT / "nulo_composicion.csv", index=False, encoding="utf-8-sig")

    # --- zonas (todas las columnas de evidencia)
    def pasos_ev(df, cols):
        return df[cols].apply(lambda r: int(sum(x != NOEV for x in r)), axis=1)

    for D in (Z, H):
        D["n_pasos_evaluados_A"] = pasos_ev(D, [c for _, c in PASOS["A"]])
        D["n_pasos_superados_A"] = D.apply(lambda z: alcance(z, PASOS["A"])[0], axis=1)
        D["n_pasos_evaluados_B"] = pasos_ev(D, [c for _, c in PASOS["B"]])
        D["n_pasos_superados_B"] = D.apply(lambda z: alcance(z, PASOS["B"])[0], axis=1)
        D["n_criterios_cumplidos"] = D[["s_forma", "s_comp", "s_tipo_zona", "s_tipo_ficha", "s_color"]].eq(PASA).sum(axis=1)
    cols_out = [c for c in Z.columns if c != "_h"]
    ZH = pd.concat([H.assign(referencia=True), Z.assign(referencia=False)], ignore_index=True)
    ZH[["referencia"] + cols_out].to_csv(OUT / "zonas.csv", index=False, encoding="utf-8-sig")

    # --- ranking por forma (una fila por ficha: su mejor zona)
    def ranking(forma):
        col_s = f"n_pasos_superados_{forma}"
        R = Z.copy()
        R["tonos_abs"] = R.tonos_r.abs()
        R = R.sort_values([col_s, "n_criterios_cumplidos", f"n_pasos_evaluados_{forma}",
                           "orden_sim_4-2-1-4-1-3", "proporcion_sim", "tonos_abs"],
                          ascending=False, na_position="last")
        R = R.drop_duplicates(["quipu_id", "record_index"])
        R.insert(0, "puesto", range(1, len(R) + 1))
        R["cae_en"] = [caida(forma, *alcance(z, PASOS[forma])) for _, z in R.iterrows()]
        return R

    RA, RB = ranking("A"), ranking("B")
    keep = ["puesto", "quipu_id", "record_index", "alias", "procedencia", "region", "variante", "grupos",
            "cuerdas", "tamaños", "valores", "faltantes_zona", "comp_tipos", "comp_p_azar",
            "comp_p_bonferroni", "s_comp", "tipo_zona", "unidad_zona", "s_tipo_zona", "tipo_ficha",
            "unidad_ficha", "p_unidad_ficha", "repartos_ficha", "s_tipo_ficha", "colores_unidades",
            "s_color", "orden_sim_4-2-1-4-1-3", "sumas_unidades", "proporcion_sim", "tonos_r",
            "contraste_previo_info", "cierre_500_500_info", "n_criterios_cumplidos"]
    RA[keep + ["n_pasos_superados_A", "n_pasos_evaluados_A", "cae_en"]].to_csv(
        OUT / "candidatos_A.csv", index=False, encoding="utf-8-sig")
    RB[keep + ["n_pasos_superados_B", "n_pasos_evaluados_B", "cae_en"]].to_csv(
        OUT / "candidatos_B.csv", index=False, encoding="utf-8-sig")

    # --- controles: Puruchuco publicado y QU0131
    ctrl = []
    for q, nota in CONTROLES.items():
        k = (q, 1)
        f = fichas[k]
        zq = Z[(Z.quipu_id == q) & (Z.record_index == 1)]
        hs_all = {n: len(t1m.VARIANTES[n](f["v"], f["c"], f["b"], f["sp"])) for n in BASE["variantes"]}
        ctrl.append({
            "quipu_id": q, "publicado_como": nota, "procedencia": f["procedencia"],
            "n_cuerdas": len(f["v"]), "nulos": int(np.isnan(f["v"]).sum()),
            "formas_detectadas(veces)": "; ".join(f"{n}:{x}" for n, x in hs_all.items() if x),
            "zonas_unicas": len(zq),
            "mejor_zona_A": "" if zq.empty else zq.sort_values("n_pasos_superados_A").iloc[-1].cuerdas,
            "pasos_A": 0 if zq.empty else int(zq.n_pasos_superados_A.max()),
            "comp_zona": "" if zq.empty else ";".join(zq.s_comp + "(" + zq.comp_tipos + ")"),
            "tipo_ficha": res["tipos"][k], "pasos_B": pasos_ficha(res, "B", k)[0],
            "suma_posicional_info": suma_posicional(f["v"], f["b"]),
            "que_publicaron": {"QU0131": "G2+G3+G4 = G1 posición por posición (Urton 2025 pp. 68-70)"}.get(
                q, "sumas y duplicados ENTRE quipus (Urton y Brezine 2007 pp. 366-375)"),
        })
    pd.DataFrame(ctrl).to_csv(OUT / "controles.csv", index=False, encoding="utf-8-sig")

    # --- sensibilidad (cada parámetro sin fuente, uno a la vez)
    barridos = [("intrusas", [0, 1, 2]), ("unicidad", ["firma", "ninguna"]), ("min_val", [1]),
                ("comp", ["1", "2", "3", "4"]), ("alfa", [0.05, 0.01]), ("decimales", [False]),
                ("min_reparto", [10]), ("min_repartos", [1]), ("color", ["sin_color_V2", "economia"]),
                ("variantes", [("V1_2+4",), ("V1_2+4", "V3_alterna"), ("V1_2+4", "V2_espacio", "V3_alterna")])]
    sens = [{"parametro": "base", "valor": "", **resumen(res)}]
    for par, vals in barridos:
        for val in vals:
            Q = {**BASE, par: val}
            r = correr(fichas, huanuco, Q, con_dist=dist if Q["min_val"] == BASE["min_val"] else None)
            sens.append({"parametro": par, "valor": str(val), **resumen(r)})
    S = pd.DataFrame(sens)
    S.to_csv(OUT / "sensibilidad.csv", index=False, encoding="utf-8-sig")

    # --- comparación con los otros intentos
    Cmp = comparar(res, fichas)
    Cmp.to_csv(OUT / "comparacion_intentos.csv", index=False, encoding="utf-8-sig")

    # --- diagramas
    dib = ["# Diagramas de try-4-m", "# ┊ = cambio de grupo (espaciado) · | = cambio de unidad (tramo de color o grupo)"
           " · ┊…┊ = cuerdas intrusas saltadas", "# Referencia: Rojas, diapositiva 5 (docs/img/huanuco-arbol-sumas.png)", ""]
    for _, z in H.iterrows():
        if z.variante == "V1_2+4":
            dib.append(diagrama("### QU1001 Huánuco (referencia, no compite) [V1_2+4]", huanuco, z._h,
                                f"tipos {z.comp_tipos} · unidad zona {z.unidad_zona}"))
    for forma, R in (("A", RA), ("B", RB)):
        dib.append(f"## Top 5 de la forma {forma}\n")
        for _, z in R.head(5).iterrows():
            zz = Z[(Z.quipu_id == z.quipu_id) & (Z.record_index == z.record_index) & (Z.cuerdas == z.cuerdas)
                   & (Z.variante == z.variante)].iloc[0]
            info = (f"{z.procedencia} [{z.region}] · composición {z.comp_tipos or '-'} ({z.s_comp}) · "
                    f"tipo ficha {z.tipo_ficha} u={z.unidad_ficha} · tipo zona {z.tipo_zona} · color {z.s_color}"
                    f" · cae en: {z.cae_en}")
            dib.append(diagrama(f"### {forma}{z.puesto}. {z.quipu_id} ({z.alias}) [{z.variante}]",
                                fichas[(z.quipu_id, z.record_index)], zz._h, "") + info + "\n")
    (OUT / "diagramas.txt").write_text("\n".join(dib), encoding="utf-8")

    # --- consola
    pd.set_option("display.width", 220)
    pd.set_option("display.max_colwidth", 60)
    print("Umbral de composición (p de la zona local de QU1001 entre tramos de 15 cuerdas):",
          f"{res['ctx']['umbral']:.4f}")
    print("\nEMBUDOS\n", E[["forma", "paso", "entran", "pasan", "no_evaluables", "fallan",
                            "QU1001_pasa_este_paso", "tasa_base_ficha_por_separado"]].to_string(index=False))
    print("\nCOMPROBACIONES\n", pd.DataFrame(chk).to_string(index=False))
    print("\nTOP 5 A\n", RA[["puesto", "quipu_id", "region", "variante", "cuerdas", "comp_tipos", "tipo_zona",
                              "tipo_ficha", "s_color", "n_pasos_superados_A", "cae_en"]].head(8).to_string(index=False))
    print("\nTOP 5 B\n", RB[["puesto", "quipu_id", "region", "variante", "cuerdas", "comp_tipos", "tipo_ficha",
                              "s_color", "n_pasos_superados_B", "cae_en"]].head(8).to_string(index=False))
    print("\nINDEPENDENCIA\n", I.to_string(index=False))
    print("\nCONTROLES\n", pd.DataFrame(ctrl).drop(columns=["que_publicaron"]).to_string(index=False))
    print("\nSENSIBILIDAD\n", S.to_string(index=False))
    print(f"\n-> {OUT}")


def resumen(res):
    eA, eB = res["emb"]["A"][0], res["emb"]["B"][0]
    fa, fb = final_set(res, "A"), final_set(res, "B")
    return {"A_por_paso": "-".join(map(str, eA.pasan)), "B_por_paso": "-".join(map(str, eB.pasan)),
            "final_A": len(fa), "final_B": len(fb),
            "fichas_final_A": " ".join(f"{q}" for q, _ in sorted(fa)),
            "fichas_final_B": " ".join(f"{q}" for q, _ in sorted(fb)),
            "QU1001_pasa_A": qu1001_pasa(res, "A"), "QU1001_pasa_B": qu1001_pasa(res, "B"),
            "umbral_comp": round(res["ctx"]["umbral"], 5)}


if __name__ == "__main__":
    main()
