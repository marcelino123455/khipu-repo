"""try-5-m · piezas comunes a las Formas C (Pareto) y D (evidencia contra el azar).

Contenido:
  1. Carga de fichas (quipu_id + record_index, nivel 1, recorded_order) y de QU1001 depurado.
  2. Zonas de 6 unidades: variantes V1–V4 copiadas de try-1-m/filtro.py (V1 = método de
     try-6/dos_cuatro.py, el del usuario). Se copian y no se importan porque filtro.py importa
     pandas al cargarse; la lógica es idéntica y el script comprueba que reproduce
     try-1-m/out/resumen.csv.
  3. Criterios por zona, cada uno con su probabilidad analítica de azar DADA LA PROPIA FICHA
     (sin barajar cuerdas, grupos ni orden):
       forma       similitud de tamaños con 4-2-1-4-1-3 / 2-2-1-4-1-3 (sin azar: descriptivo)
       composición pares vecinos iguales, 2:1 o 10:1; distribución exacta por programación
                   dinámica con los valores de la ficha
       color       alternancia de 2 colores en las 6 unidades; distribución exacta dadas las
                   frecuencias de color de la ficha
       espacio     rango del hueco previo a la zona entre los huecos de la ficha
       tipo        unidad dominante propia (binomial sobre valores distintos + Bonferroni),
                   copiada de try-2-m/c7_calculados.py
Solo usa la biblioteca estándar y numpy (el Python 3.14 del equipo no trae pandas ni scipy).
"""
import csv
import math
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from statistics import NormalDist

import numpy as np

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
DATA = REPO / "data"
OUT = ROOT / "out"

SQL = """SELECT quipu_id, record_index, recorded_order, total_value, color_pattern,
                okr_group_id, group_spacing_cm
         FROM cord WHERE okr_level = 1 ORDER BY quipu_id, record_index, recorded_order"""

SQL_CERO_VERIFICADO = """SELECT c.quipu_id, c.record_index, c.recorded_order,
       CASE WHEN c.total_value IS NULL AND c.value_status = 'no_knots'
                      AND o.TERMINATION IN ('K', 'U', 'D')
            THEN 0 ELSE c.total_value END,
       c.color_pattern, c.okr_group_id, c.group_spacing_cm
FROM cord AS c
LEFT JOIN okr_cord AS o ON c.cord_id LIKE 'okr:%'
    AND o.CORD_ID = CAST(substr(c.cord_id, instr(c.cord_id, 'cord:') + 5) AS INT)
WHERE c.okr_level = 1
ORDER BY c.quipu_id, c.record_index, c.recorded_order"""

# Tamaños de las 6 categorías locales: Rojas, diapositiva 5 (docs/img/huanuco-arbol-sumas.png;
# docs/lecturas.md §1b) = ficha QU1001 G3+G4; y el documento de 1549 sin oro ni plata
# (Helmer pp. 40–41; books/book-to-sol/quipu-chupachos-1549.md §3), como en try-3-m.
TAM_REF = {"ficha 4-2-1-4-1-3": [4, 2, 1, 4, 1, 3], "documento 2-2-1-4-1-3": [2, 2, 1, 4, 1, 3]}

MAX_INTRUSAS = 3          # de try-1-m (supuesto del equipo allí)
MIN_VAL_UNIDAD = 10       # de try-2-m/c7 (supuesto del equipo allí)
MAX_U = 1000              # de try-2-m/c7: unidades candidatas 2..1000
N_UNIDADES = MAX_U - 1    # Bonferroni por probar 999 unidades
ND = NormalDist()


# =============================================================== 1. carga
def _ficha(q, ri, rows, b=None, sp=None):
    v = np.array([np.nan if r[3] is None else float(r[3]) for r in rows])
    c = [r[4] or "" for r in rows]
    if b is None:
        gid = [(-1 if r[5] is None else r[5]) for r in rows]
        b = grupos(gid)
        sp = np.array([np.nan if rows[a][6] is None else float(rows[a][6]) for a, _ in b])
    return {"quipu_id": q, "record_index": ri, "v": v, "c": c, "b": b, "sp": sp,
            "orden": [r[2] for r in rows]}


def cargar_corpus(cero_verificado=False):
    edicion = "large" if cero_verificado else "medium"
    ruta = DATA / edicion / "quipus.sqlite"
    sql = SQL_CERO_VERIFICADO if cero_verificado else SQL
    filas = {}
    with closing(sqlite3.connect(f"{ruta.as_uri()}?mode=ro", uri=True)) as con:
        prov = dict(con.execute("SELECT quipu_id, provenance FROM quipu"))
        alias = dict(con.execute("SELECT quipu_id, alias FROM quipu"))
        for r in con.execute(sql):
            if r[0] == "QU1001":
                continue
            filas.setdefault((r[0], r[1]), []).append(r)
    fichas = [_ficha(q, ri, rows) for (q, ri), rows in filas.items()]
    for f in fichas:
        f["provenance"] = prov.get(f["quipu_id"])
        f["alias"] = alias.get(f["quipu_id"])
        f["region"] = region(f["provenance"])
    return fichas


def cargar_huanuco():
    """QU1001 DEPURADO (AGENTS.md, error 2): G1–G4 = cuerdas 1–21. Fuera G5 (68 40 40),
    G6–G7 (cierre 500/500) y las subsidiarias (nivel 2, ya excluidas por el SQL)."""
    ruta = DATA / "huanuco" / "quipus.sqlite"
    with closing(sqlite3.connect(f"{ruta.as_uri()}?mode=ro", uri=True)) as con:
        rows = list(con.execute(SQL))
    with open(DATA / "huanuco" / "model_group_spacing.csv", encoding="utf-8-sig") as fh:
        sp_rows = list(csv.DictReader(fh))[:4]                       # G1..G4
    b = [(int(r["first_order"]) - 1, int(r["last_order"])) for r in sp_rows]
    sp = np.array([float(r["group_spacing_cm"]) for r in sp_rows])  # ilustrativo
    f = _ficha("QU1001", 1, rows[:b[-1][1]], b, sp)
    f.update(provenance="Huánuco (reconstrucción, sierra)", alias="QU1001", region="sierra")
    return f


SIERRA = re.compile(r"leymebamba|cuzco|cusco", re.I)
VALLE = re.compile(r"incahuasi", re.I)
COSTA = re.compile(r"pachac|\bica\b|ica[ /,]|nazca|nasca|paracas|huaquerones|armatambo|puruchuco|"
                   r"huacho|chancay|lima|pisco|ocucaje|callango|callengo|ullujalla|ullujaya|santa|"
                   r"huaura|lur[ií]n|arica|lluta|chuquitanta|cajamarquilla|maranga|marquez|"
                   r"atarco|tambo colorado|acari|coast|costa|huando|la molina|copara|cacatilla|puntilla", re.I)
DESCONOCIDA = re.compile(r"^(peru|aankoop|donation.*)$", re.I)


def region(p):
    """Clasificación aproximada del texto de provenance (regex inspirada en try-2-m)."""
    if not p or DESCONOCIDA.match(p.strip()):
        return "desconocida"
    if SIERRA.search(p):
        return "sierra"
    if VALLE.search(p):
        return "valle medio (Cañete)"
    if COSTA.search(p) or p.strip().lower() == "ica":
        return "costa"
    return "otra"


# =============================================================== 2. zonas (try-1-m)
# --- copiado de try-1-m/filtro.py (que a su vez generaliza try-6/dos_cuatro.py) ---
def grupos(gid):
    b, s = [], 0
    for i in range(1, len(gid) + 1):
        if i == len(gid) or gid[i] != gid[s]:
            b.append((s, i))
            s = i
    return b


def tramos(c, a, e):
    out, s = [], a
    for i in range(a + 1, e + 1):
        if i == e or c[i] != c[s]:
            out.append((s, i))
            s = i
    return out


def con_color(c, a, e):
    return all(c[i] for i in range(a, e))


def v1_dos_cuatro(v, c, b, sp):
    out = []
    for j in range(len(b) - 1):
        t1, t2 = tramos(c, *b[j]), tramos(c, *b[j + 1])
        if len(t1) == 2 and len(t2) == 4 and con_color(c, b[j][0], b[j + 1][1]):
            out.append({"grupos": [j, j + 1], "partes": t1 + t2, "intrusas": 0,
                        "firma": tuple(e - s for s, e in t1 + t2)})
    return out


def v2_espacio(v, c, b, sp):
    out = []
    n = len(b)
    for j in range(n):
        idx, k, intr = [], j, 0
        while k < n and len(idx) < 6:
            if b[k][1] - b[k][0] == 1 and idx and intr < MAX_INTRUSAS and k + 1 < n:
                intr += 1
            else:
                idx.append(k)
            k += 1
        if len(idx) < 6:
            break
        if b[idx[0]][1] - b[idx[0]][0] == 1:
            continue
        if intr and any(b[m][1] - b[m][0] == 1 for m in idx):
            continue
        internos = [sp[m] for m in range(idx[0], idx[-1])]
        antes = sp[j - 1] if j > 0 else np.inf
        despues = sp[idx[-1]] if idx[-1] < n - 1 else np.inf
        if any(np.isnan(x) for x in internos) or np.isnan(antes) or np.isnan(despues):
            continue
        if min(antes, despues) > max(internos) and not (np.isinf(antes) and np.isinf(despues)):
            out.append({"grupos": idx, "partes": [b[m] for m in idx], "intrusas": intr,
                        "firma": tuple(b[m][1] - b[m][0] for m in idx)})
    return out


def v3_alterna(v, c, b, sp):
    out = []
    for k in (1, 2):
        for j in range(len(b) - k + 1):
            a, e = b[j][0], b[j + k - 1][1]
            T = [t for g in b[j:j + k] for t in tramos(c, *g)]
            if len(T) != 6 or not con_color(c, a, e):
                continue
            cols = [c[s] for s, _ in T]
            A, B = cols[0], cols[1]
            if A != B and all(cols[i] == (A if i % 2 == 0 else B) for i in range(6)):
                out.append({"grupos": list(range(j, j + k)), "partes": T, "intrusas": 0,
                            "firma": tuple(e2 - s for s, e2 in T)})
    return out


def serie(c, a, e):
    n = e - a
    if not con_color(c, a, e):
        return None
    ancla = c[a]
    for p in (3, 4, 5):
        pos = [i for i in range(a, e) if c[i] == ancla]
        if pos == list(range(a, e, p)) and (n >= 2 * p or n <= p):
            return ancla, p
    return None


def v4_serie(v, c, b, sp):
    unid = []
    for j, (a, e) in enumerate(b):
        s = serie(c, a, e)
        if unid and s and unid[-1]["serie"] and s[0] == unid[-1]["serie"][0] and e - a <= 3:
            unid[-1]["fin"] = e
            unid[-1]["grupos"].append(j)
            continue
        unid.append({"ini": a, "fin": e, "serie": s, "grupos": [j]})
    ok = lambda u, a: u["serie"] and u["serie"][0] == a and u["fin"] - u["ini"] > 3
    out, i = [], 0
    while i < len(unid):
        if not unid[i]["serie"] or unid[i]["fin"] - unid[i]["ini"] <= 3:
            i += 1
            continue
        a, k = unid[i]["serie"][0], i
        while k < len(unid) and ok(unid[k], a):
            k += 1
        run = unid[i:k]
        if len(run) == 6:
            out.append({"grupos": [g for u in run for g in u["grupos"]],
                        "partes": [(u["ini"], u["fin"]) for u in run],
                        "intrusas": sum(len(u["grupos"]) - 1 for u in run),
                        "firma": ("serie", a) + tuple(u["fin"] - u["ini"] for u in run)})
        i = max(k, i + 1)
    return out


VARIANTES = {"V1_2+4": v1_dos_cuatro, "V2_espacio": v2_espacio,
             "V3_alterna": v3_alterna, "V4_serie": v4_serie}
# --- fin de lo copiado de try-1-m/filtro.py ---


def zonas(f):
    """Todas las zonas de 6 unidades de la ficha. Una zona hallada por varias variantes se
    une en una sola fila (mismas partes). 'duplicado' = la misma firma aparece 2+ veces en la
    ficha dentro de una variante (try-1-m); try-6 exigía 'exactamente una vez'."""
    z = {}
    for nombre, fn in VARIANTES.items():
        hs = fn(f["v"], f["c"], f["b"], f["sp"])
        firmas = [h["firma"] for h in hs]
        for h in hs:
            key = tuple(h["partes"])
            d = z.setdefault(key, {"partes": h["partes"], "grupos": h["grupos"], "variantes": [],
                                   "intrusas": h["intrusas"], "duplicado": False})
            d["variantes"].append(nombre)
            d["duplicado"] |= firmas.count(h["firma"]) > 1
    return list(z.values())


# =============================================================== 3. pruebas
def mid_p(pmf, x):
    """p = P(X >= x) y mid-p de Lancaster = P(X > x) + P(X = x)/2."""
    p = float(pmf[x:].sum())
    return min(1.0, p), min(1.0, float(pmf[x + 1:].sum() + 0.5 * pmf[x]))


def colas_pmf(pmf):
    """Masas alcanzables y sus colas exactas y mid-p, en orden del estadístico."""
    cola = np.cumsum(pmf[::-1])[::-1].clip(0, 1)
    ok = pmf > 0
    return pmf[ok], cola[ok], (cola - 0.5 * pmf)[ok]


# ---------- forma
def forma(partes):
    tam = np.array([e - s for s, e in partes], float)
    best = (-1.0, "")
    for k, ref in TAM_REF.items():
        r = np.array(ref, float)
        s = 1 - 0.5 * np.abs(tam / tam.sum() - r / r.sum()).sum()
        best = max(best, (float(s), k))
    return best


# ---------- composición
def relacion(U):
    a, b = U[:, None], U[None, :]
    pos = (a > 0) & (b > 0)
    return (pos & ((a == b) | (a == 2 * b) | (b == 2 * a) | (a == 10 * b) | (b == 10 * a))).astype(float)


def es_rel(a, b):
    return a > 0 and b > 0 and (a == b or a == 2 * b or b == 2 * a or a == 10 * b or b == 10 * a)


def secuencia_zona(v, partes):
    """Valores de la zona en orden; NaN = sin valor o salto entre partes no contiguas
    (intrusas), donde no hay par vecino que evaluar."""
    seq = []
    for i, (s, e) in enumerate(partes):
        if i and s != partes[i - 1][1]:
            seq.append(np.nan)
        seq.extend(v[s:e].tolist())
    return seq


def prueba_composicion(f, partes):
    """Nulo: cada valor conocido de la zona sale, independiente, de la distribución empírica de
    valores conocidos de la ficha; los NULL quedan donde están (NULL != 0). Se calcula la
    distribución EXACTA del n.º de pares vecinos en relación (igual, 2:1, 10:1) con programación
    dinámica sobre (cuenta, último valor): incluye la dependencia por solapamiento de pares."""
    seq = secuencia_zona(f["v"], partes)
    known = [not np.isnan(x) for x in seq]
    m = sum(known[i] and known[i - 1] for i in range(1, len(seq)))
    x = sum(es_rel(seq[i - 1], seq[i]) for i in range(1, len(seq)) if known[i] and known[i - 1])
    vals = f["v"][~np.isnan(f["v"])]
    if m == 0 or len(vals) == 0:
        return {"comp_pares": m, "comp_rel": x, "comp_esperado": np.nan, "comp_kappa": np.nan,
                "comp_p": np.nan, "comp_midp": np.nan, "comp_pmin": np.nan}
    U, cnt = np.unique(vals, return_counts=True)
    fr = cnt / cnt.sum()
    R = relacion(U)
    sin_relacion = 1 - R
    q = float(fr @ R @ fr)
    tot = np.zeros(m + 1)
    tot[0] = 1.0
    P = None
    for xv in seq:
        if np.isnan(xv):
            if P is not None:
                tot, P = P.sum(1), None
            continue
        if P is None:
            P = tot[:, None] * fr[None, :]
        else:
            S = P @ R
            new = P @ sin_relacion
            new[1:] += S[:-1]
            P = new * fr[None, :]
    pmf = P.sum(1) if P is not None else tot
    E = m * q
    p, mp = mid_p(pmf, x)
    nulo = colas_pmf(pmf)
    return {"comp_pares": m, "comp_rel": x, "comp_esperado": E,
            "comp_kappa": (x - E) / (m - E) if m - E > 1e-12 else np.nan,
            "comp_p": p, "comp_midp": mp, "comp_pmin": float(nulo[1][-1]),
            "_comp_nulo": nulo}


# ---------- color
def dominante(c, s, e):
    """Color más frecuente de la unidad; a igualdad, el que aparece primero."""
    cnt = {}
    for x in c[s:e]:
        cnt[x] = cnt.get(x, 0) + 1
    return max(cnt, key=lambda k: (cnt[k], -c[s:e].index(k)))


def prueba_color(f, partes, b):
    """Estadístico A = n.º de i en 3..6 con d_i = d_{i-2} != d_{i-1} (A = 4: dos colores que se
    turnan, como AB W AB W AB W). Nulo: el color de cada unidad sale de las frecuencias de color
    de la ficha; cuando dos unidades vecinas son tramos del MISMO grupo, por construcción tienen
    colores distintos y el nulo lo respeta (se excluye el color anterior). No se baraja nada."""
    d = [dominante(f["c"], s, e) for s, e in partes]
    if any(x == "" for x in d):
        return {"colores": " ".join(x or "?" for x in d), "color_A": np.nan, "color_kappa": np.nan,
                "color_p": np.nan, "color_midp": np.nan, "color_pmin": np.nan}
    grp = [next(j for j, (ga, ge) in enumerate(b) if ga <= s < ge) for s, _ in partes]
    forzado = [False] + [grp[i] == grp[i - 1] and partes[i][0] == partes[i - 1][1] for i in range(1, 6)]
    A = sum(d[i] == d[i - 2] and d[i] != d[i - 1] for i in range(2, 6))
    cols = [x for x in f["c"] if x]
    U = sorted(set(cols))
    pi = np.array([cols.count(u) for u in U], float)
    pi /= pi.sum()
    V = len(U)
    libre = np.tile(pi, (V, 1))                                   # T[a, b] = P(siguiente b | anterior a)
    forz = np.where(np.eye(V, dtype=bool), 0.0, libre)
    den = forz.sum(1, keepdims=True)
    forz = np.divide(forz, den, out=np.zeros_like(forz), where=den > 0)
    T = lambda i: forz if forzado[i] else libre
    P = np.zeros((5, V, V))
    P[0] = pi[:, None] * T(1)
    inc = np.zeros((V, V, V), bool)                               # inc[a, b, n] = (n == a) & (n != b)
    for a in range(V):
        inc[a, :, a] = True
        inc[a, a, a] = False
    for i in range(2, 6):
        Q = P[:, :, :, None] * T(i)[None, None, :, :]             # (c, a, b, n)
        new = np.zeros_like(P)
        sin = np.where(inc[None], 0.0, Q).sum(1)                  # (c, b, n)
        con = np.where(inc[None], Q, 0.0).sum(1)
        new += sin
        new[1:] += con[:-1]
        P = new
    pmf = P.sum((1, 2))
    E = float((np.arange(5) * pmf).sum())
    p, mp = mid_p(pmf, A)
    nulo = colas_pmf(pmf)
    return {"colores": " ".join(d), "color_A": A,
            "color_kappa": (A - E) / (4 - E) if 4 - E > 1e-12 else np.nan,
            "color_p": p, "color_midp": mp, "color_pmin": float(nulo[1][-1]),
            "_color_nulo": nulo}


# ---------- espacio
def prueba_espacio(f, partes):
    """Hueco después del grupo anterior a la zona (frontera estatal/local, Rojas: «entre la
    cuerda 6 y la 7 … debería haber un espacio»). Nulo: ese hueco es uno cualquiera de los
    huecos de la ficha (intercambiables). p = proporción de huecos >= el observado."""
    b, sp = f["b"], f["sp"]
    j0 = next(j for j, (ga, ge) in enumerate(b) if ga <= partes[0][0] < ge)
    gaps = np.array(sp[:-1], float)
    gaps = gaps[~np.isnan(gaps)]
    g = sp[j0 - 1] if j0 > 0 and partes[0][0] == b[j0][0] else np.nan
    if np.isnan(g) or len(gaps) < 2:
        return {"esp_cm": g, "esp_rango": np.nan,
                "esp_p": np.nan, "esp_midp": np.nan, "esp_pmin": np.nan, "esp_n": len(gaps)}
    n = len(gaps)
    nulo = colas_pmf(np.unique(gaps, return_counts=True)[1] / n)
    p = float((gaps >= g).sum() / n)
    mp = float(((gaps > g).sum() + 0.5 * (gaps == g).sum()) / n)
    return {"esp_cm": g, "esp_rango": float((gaps < g).sum() / (n - 1)), "esp_p": p,
            "esp_midp": mp, "esp_pmin": float(nulo[1][-1]), "esp_n": n, "_esp_nulo": nulo}


# ---------- tipo de cuenta (de try-2-m/c7_calculados.py, en escala logarítmica)
def log_cola_binomial(n, x, q):
    """log P(X >= x), X ~ Binomial(n, q). Igual que c7.cola_binomial, sin desbordamiento."""
    i = np.arange(x, n + 1)
    lt = (np.array([math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) for k in i])
          + i * math.log(q) + (n - i) * math.log1p(-q))
    mx = lt.max()
    return float(mx + math.log(np.exp(lt - mx).sum()))


def prueba_unidad(v, min_val=MIN_VAL_UNIDAD):
    """Unidad u (2..1000) cuyos múltiplos aparecen entre los VALORES DISTINTOS de la ficha más
    de lo esperable (1 de cada u). Se elige la de menor cola binomial; a igualdad, la mayor.
    Copiado de try-2-m/c7_calculados.py (unidad_dominante). Julien 1988 pp. 264, 268–269:
    cada provincia tiene su unidad (1 % de su total ideal)."""
    k = v[~np.isnan(v)]
    k = np.array(sorted(set(k[k >= min_val].astype(int).tolist())))
    if len(k) < 4:
        return {"n_valores_distintos": len(k), "unidad": np.nan, "cobertura": np.nan,
                "unidad_p": np.nan, "unidad_p_bonf": np.nan, "tipo_evidencia": np.nan}
    mejor = (1, 0.0, 0.0)                                        # (u, cobertura, log p)
    for u in range(2, min(int(k.max()), MAX_U) + 1):
        x = int((k % u == 0).sum())
        if x < 3:
            continue
        lp = log_cola_binomial(len(k), x, 1 / u)
        if lp < mejor[2] - 1e-12 or (abs(lp - mejor[2]) <= 1e-12 and u > mejor[0]):
            mejor = (u, x / len(k), lp)
    u, cob, lp = mejor
    lpb = min(0.0, lp + math.log(N_UNIDADES))
    return {"n_valores_distintos": len(k), "unidad": u if lp < 0 else np.nan, "cobertura": cob,
            "unidad_p": math.exp(lp), "unidad_p_bonf": math.exp(lpb),
            "tipo_evidencia": -lpb / math.log(10)}


# repartos de c7 (informativo; sus topes son supuestos del equipo en try-2-m)
REPARTOS = {}
for _k in (3, 6, 7, 9):
    for _T in range(100, 10001, 100):
        _x = _T / _k
        if _x != int(_x):
            REPARTOS.setdefault((math.floor(_x), math.ceil(_x)), f"{_T}/{_k}")


def repartos_c7(v):
    k = v[~np.isnan(v)]
    s = set(k[k >= 10].astype(int).tolist())
    pares = [(a, a + 1) for a in s if a >= 100 and a + 1 in s]
    hits = sorted({REPARTOS[p] for p in pares if p in REPARTOS})
    return {"repartos_c7": len(hits), "repartos_detalle": ";".join(hits[:6]),
            "repartos_flag_c7": int(len(hits) >= 2 and len(hits) >= 0.5 * len(pares)) if len(s) >= 4 else np.nan}


# ---------- combinación (Forma D)
def z_de_p(p):
    """z tal que P(Z >= z) = p (precisa también para p diminutos)."""
    p = min(max(p, 1e-300), 1 - 1e-16)
    return -ND.inv_cdf(p)


def stouffer(ps):
    if not ps:
        return np.nan, np.nan
    Z = sum(z_de_p(p) for p in ps) / math.sqrt(len(ps))
    return Z, max(1e-300, 0.5 * math.erfc(Z / math.sqrt(2)))


def fisher(ps):
    """Fisher: X = -2 Σ ln p ~ χ² con 2k g.l.; supervivencia en forma cerrada (g.l. pares)."""
    if not ps:
        return np.nan
    h = -sum(math.log(max(p, 1e-300)) for p in ps)            # X/2
    k = len(ps)
    lt = [-h + i * math.log(h) - math.lgamma(i + 1) if h > 0 else (0.0 if i == 0 else -np.inf)
          for i in range(k)]
    mx = max(lt)
    return min(1.0, math.exp(mx) * sum(math.exp(t - mx) for t in lt))


def bh(ps):
    """q-valores de Benjamini–Hochberg."""
    ps = np.asarray(ps, float)
    n = len(ps)
    o = np.argsort(ps)
    q = np.empty(n)
    acc = 1.0
    for r in range(n - 1, -1, -1):
        acc = min(acc, ps[o[r]] * n / (r + 1))
        q[o[r]] = acc
    return q


# =============================================================== 4. dibujo
def diagrama(titulo, f, partes, extra=""):
    """Formato del usuario (try-6): grupos primero (┊) y luego tramos de color (|) dentro del
    grupo; ┊…┊ marca un salto de cuerdas intrusas. Debajo, las 6 unidades U1..U6."""
    v, c, b = f["v"], f["c"], f["b"]
    gidx = {}
    for j, (ga, ge) in enumerate(b):
        for i in range(ga, ge):
            gidx[i] = j
    filas, marcas, prev = ["", "", ""], [], None
    for u, (s, e) in enumerate(partes):
        for i in range(s, e):
            cel = (str(f["orden"][i]), "?" if np.isnan(v[i]) else str(int(v[i])), c[i] or "-")
            w = max(map(len, cel))
            if prev is not None:
                if i != prev + 1:
                    sep = " ┊…┊ "
                elif gidx[i] != gidx[prev]:
                    sep = " ┊ "
                elif c[i] != c[prev]:
                    sep = " | "
                else:
                    sep = " "
                filas = [x + sep for x in filas]
            if i == s:
                marcas.append(len(filas[0]))
            filas = [x + y.rjust(w + 1) for x, y in zip(filas, cel)]
            prev = i
    marcas.append(len(filas[0]))
    lab = ""
    for u in range(6):
        a, z = marcas[u], marcas[u + 1]
        lab = lab.ljust(a) + f"U{u + 1}".center(max(2, z - a - (2 if u < 5 else 0)))
    return "\n".join([titulo] + ([extra] if extra else []) +
                     ["cuerda:" + filas[0], "valor :" + filas[1], "color :" + filas[2],
                      "       " + lab, ""])
