"""try-2-m: COMPOSICIÓN de valores ("partes que suman un todo") sobre los candidatos
estructurales (try-6 y, si existe, try-1-m). Sin valores absolutos y sin barajado.

Cada criterio está respaldado por una fuente (ver README.md, grafo de decisiones):
  C1 unidad común   : los valores de la zona local son múltiplos de una unidad u >= 10
                      (>= 80 % de los valores conocidos), excluyendo 10/100/1000 (eso es
                      solo redondeo decimal). En Huánuco sale u = 40.
                      [Julien 1988 p. 264: 40 pachacas x 1 % = 40; charla yt-vid §5]
  C2 proporciones   : en la zona local aparecen las relaciones del documento de 1549:
                      par 2:1 (plumas 120 : miel 60), par 10:1 (cumbicos 400 : tintes 40),
                      cuerda sola grande (ovejas 240) y serie de >= 3 iguales (40 40 40).
                      Fracción de 4. NO se exige ABAB (no está en el documento).
                      [books/book-to-sol/quipu-chupachos-1549.md §2-3]
  C3 partición      : en la ficha hay >= 2 pares de cuerdas vecinas iguales (>= 10) y son
                      >= 20 % de los pares evaluables:
                      un total dividido en partes iguales (400+400, 150+150, 500+500).
                      [Urton & Brezine 2007 p. 362; charla yt-vid §3, §6]
  C4 cuerda-suma    : alguna cuerda fuera de un grupo es igual a la suma de ese grupo
                      (tolerancia 1 % de la suma, sin mínimo: con sumas < 100 debe ser exacta). Se reporta; QU1001 no la
                      tiene (sus totales son implícitos), así que no se exige.
                      [Pärssinen & Kiviharju 2004 PDF 7; Urton & Brezine 2007 pp. 363, 368]
  C5 contraste      : el espacio entre grupos que precede a la zona local es mayor que la
                      mediana de espacios de la ficha (frontera estatal/local).
                      [charla yt-vid §4 y preguntas; QU1001 model_group_spacing: 4 cm > mediana]
  C6 cierre 500/500 : se REPORTA pero no puntúa: casi todo el corpus es de costa y ahí no se
                      espera. [charla yt-vid §10; Julien 1988 p. 268]
  Valores irregulares: no se penalizan. [Urton & Brezine 2007 p. 371]

Orden final = número de criterios C1-C3 y C5 cumplidos (C2 cuenta si >= 0.5), luego C2,
luego menos faltantes. Sin pesos.

Uso (desde la raíz del repo):  python try-2-m/composicion.py
"""
import re
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
DATA = REPO / "data"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

MIN_VAL, TOL_SUMA, COB_UNIDAD = 10, 0.01, 0.8
MAX_ZONA = 40   # cuerdas; zona local de Huánuco = 15. Más largo: las relaciones salen por tamaño (suposición del equipo)
SQL = """SELECT quipu_id, record_index, recorded_order, total_value, color_pattern,
                okr_group_id, group_spacing_cm
         FROM cord WHERE okr_level = 1 ORDER BY quipu_id, record_index, recorded_order"""
COSTA = re.compile(r"pachacamac|ica|nazca|nasca|paracas|huaquerones|armatambo|puruchuco|"
                   r"huacho|chancay|lima|pisco|ocucaje|callango|ullujalla|santa|huaura|"
                   r"lur[ií]n|r[ií]mac|ancon|ancón|chimu|chim[uú]|trujillo|arica", re.I)


# ------------------------------------------------------------------ utilidades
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


def eq(a, b, tol=TOL_SUMA):
    return abs(a - b) <= max(1.0, tol * max(a, b))


# ------------------------------------------------------------------ criterios
def c1_unidad(z):
    """Mayor unidad u >= 10 que divide a >= 80 % de los valores conocidos (>0)."""
    k = z[~np.isnan(z)]
    k = k[k > 0].astype(int)
    if len(k) < 4:
        return np.nan, None
    for u in range(int(k.max()), MIN_VAL - 1, -1):
        if u in (10, 100, 1000, 10000):   # potencia de 10 = redondeo decimal, no unidad proporcional
            continue
        if (k % u == 0).mean() >= COB_UNIDAD and (k >= u).sum() >= 3:
            return 1.0, u
    return 0.0, None


def c2_proporciones(z, T):
    """Fracción de las 4 relaciones del documento presentes en la zona local."""
    k = ~np.isnan(z)
    if k.sum() < 4:
        return np.nan, ""
    hits = []
    pares = [(z[i], z[i + 1]) for i in range(len(z) - 1) if k[i] and k[i + 1] and min(z[i], z[i + 1]) > 0]
    if any(a == 2 * b or b == 2 * a for a, b in pares):
        hits.append("2:1")
    if any(a == 10 * b or b == 10 * a for a, b in pares):
        hits.append("10:1")
    med = np.median(z[k])
    if any(e - s == 1 and k[s] and z[s] >= 2 * med and z[s] >= MIN_VAL for s, e in T):
        hits.append("sola-grande")
    run = best = 1
    for i in range(1, len(z)):
        run = run + 1 if k[i] and k[i - 1] and z[i] == z[i - 1] and z[i] > 0 else 1
        best = max(best, run)
    if best >= 3:
        hits.append("serie>=3")
    return len(hits) / 4, "+".join(hits)


def c3_particion(v):
    """>= 2 pares vecinos iguales (>= 10) y que sean >= 20 % de los pares evaluables.
    La tasa evita que una ficha larga cumpla solo por tamaño (umbral: suposición del equipo;
    QU1001 da 0,47)."""
    ev = [(v[i], v[i + 1]) for i in range(len(v) - 1)
          if not np.isnan(v[i]) and not np.isnan(v[i + 1]) and min(v[i], v[i + 1]) >= MIN_VAL]
    n = sum(a == b for a, b in ev)
    tasa = n / len(ev) if ev else np.nan
    if not ev:
        return np.nan, 0
    return float(n >= 2 and tasa >= 0.2), f"{n}/{len(ev)}"


def c4_cuerda_suma(v, b):
    S = [v[a:e].sum() if not np.isnan(v[a:e]).any() else np.nan for a, e in b]
    hits = []
    for gi, (a, e) in enumerate(b):
        if e - a < 2 or np.isnan(S[gi]) or S[gi] < MIN_VAL:
            continue
        for i in range(len(v)):
            if not (a <= i < e) and not np.isnan(v[i]) and abs(v[i] - S[gi]) <= TOL_SUMA * S[gi]:
                hits.append(f"c{i + 1}={int(v[i])}~G{gi + 1}({int(S[gi])})")
    return float(bool(hits)), ";".join(hits[:5])


def c5_contraste(sp, b, j):
    """Espacio después del grupo previo a la zona (> mediana de los espacios de la ficha)."""
    gaps = np.array([sp[e - 1] for a, e in b[:-1]], float)
    if j == 0 or np.isnan(gaps).all() or np.isnan(gaps[j - 1]):
        return np.nan, None
    return float(gaps[j - 1] > np.nanmedian(gaps)), gaps[j - 1]


def c6_cierre(v):
    a, b = v[-2], v[-1]
    rest = v[:-2][~np.isnan(v[:-2])]
    if np.isnan(a) or np.isnan(b) or len(rest) < 3:
        return np.nan
    return float(a == b and a >= MIN_VAL and a > rest.max() * 0.5)


def evaluar(v, c, sp, b, a0, e0):
    """Zona local = cuerdas [a0, e0). Los tramos se cortan por grupo y por color."""
    z = v[a0:e0]
    T = []
    for ga, ge in b:
        lo, hi = max(ga, a0), min(ge, e0)
        if lo < hi:
            T += [(s - a0, e - a0) for s, e in tramos(c, lo, hi)]
    j = next(i for i, (ga, ge) in enumerate(b) if ga <= a0 < ge)
    r = {"zona_cuerdas": len(z)}
    if len(z) > MAX_ZONA:
        r["C1_unidad"], r["unidad"] = np.nan, None
        r["C2_proporciones"], r["C2_detalle"] = np.nan, f"zona de {len(z)} cuerdas > {MAX_ZONA}"
    else:
        r["C1_unidad"], r["unidad"] = c1_unidad(z)
        r["C2_proporciones"], r["C2_detalle"] = c2_proporciones(z, T)
    r["C3_particion"], r["pares_iguales"] = c3_particion(v)
    r["C4_cuerda_suma"], r["C4_detalle"] = c4_cuerda_suma(v, b)
    r["C5_contraste"], r["espacio_previo_cm"] = c5_contraste(sp, b, j)
    r["C6_cierre_reportado"] = c6_cierre(v)
    r["faltantes_zona"] = int(np.isnan(z).sum())
    falta = [n for n in ("C1_unidad", "C2_proporciones", "C5_contraste") if np.isnan(r[n])]
    r["no_evaluable"] = ",".join(falta)
    ok = [r["C1_unidad"] == 1, r["C2_proporciones"] >= 0.5, r["C3_particion"] == 1, r["C5_contraste"] == 1]
    r["criterios_cumplidos"] = int(sum(bool(x) for x in ok))
    return r


# ------------------------------------------------------------------ candidatos
def leer_candidatos():
    fuentes = []
    p1 = REPO / "try-1-m" / "out" / "hallazgos.csv"
    p6 = REPO / "try-6" / "out" / "hallazgos.csv"
    for nombre, p in (("try-1-m", p1), ("try-6", p6)):
        if not p.exists():
            continue
        d = pd.read_csv(p)
        if "seleccionado" in d.columns:
            d = d[d.seleccionado.astype(str).str.lower().isin(["true", "1"])]
        d["fuente"] = nombre
        fuentes.append(d)
    C = pd.concat(fuentes, ignore_index=True)
    if "record_index" not in C.columns:
        C["record_index"] = 1
    if "grupos" not in C.columns:
        C["grupos"] = ""
    C["grupos"] = C["grupos"].fillna("").astype(str)
    C = C[C.quipu_id != "QU1001"]
    for col in ("cuerda_ini", "cuerda_fin", "variante"):
        if col not in C.columns:
            C[col] = np.nan
    key = ["quipu_id", "record_index", "grupos", "cuerda_ini", "cuerda_fin"]
    C["variante"] = C["variante"].fillna("2+4 (try-6)").astype(str)
    var = C.groupby(key, dropna=False)["variante"].agg(lambda x: "/".join(sorted(set(x))))
    fue = C.groupby(key, dropna=False)["fuente"].agg(lambda x: "/".join(sorted(set(x))))
    return pd.concat([var, fue], axis=1).reset_index()


def zona(row, b):
    """Rango de cuerdas [a0, e0) de la zona local declarada por el filtro estructural."""
    if "cuerda_ini" in row and pd.notna(row.get("cuerda_ini")):
        return int(row["cuerda_ini"]) - 1, int(row["cuerda_fin"])
    m = [int(x) for x in re.findall(r"G(\d+)", row["grupos"])]
    if not m:
        return 0, b[-1][1]               # sin zona declarada: toda la ficha
    return b[min(m) - 1][0], b[max(m) - 1][1]


def main():
    con = sqlite3.connect(DATA / "medium" / "quipus.sqlite")
    corpus = pd.read_sql(SQL, con)
    prov = pd.read_sql("SELECT quipu_id, provenance FROM quipu", con).set_index("quipu_id").provenance
    H = pd.read_sql(SQL, sqlite3.connect(DATA / "huanuco" / "quipus.sqlite"))
    sp = pd.read_csv(DATA / "huanuco" / "model_group_spacing.csv", encoding="utf-8-sig")
    hb = [(int(a) - 1, int(z)) for a, z in zip(sp.first_order, sp.last_order)]
    hsp = np.full(len(H), np.nan)
    for (a, z), s in zip(hb, sp.group_spacing_cm):
        hsp[a:z] = s

    filas_ctrl = []
    r = evaluar(H.total_value.to_numpy(float), H.color_pattern.fillna("").to_numpy(), hsp, hb, 6, 21)
    filas_ctrl.append({"control": "QU1001 Huánuco, zona G3+G4", "quipu_id": "QU1001", **r,
                       "esperado": "C1 (u=40), C2=1, C3 y C5 sí; C4 no (totales implícitos); C6 sí (sierra)"})

    C = leer_candidatos()
    filas = []
    for _, row in C.iterrows():
        g = corpus[(corpus.quipu_id == row.quipu_id) & (corpus.record_index == row.record_index)]
        if g.empty:
            continue
        v = g.total_value.to_numpy(float)
        c = g.color_pattern.fillna("").to_numpy()
        s = g.group_spacing_cm.to_numpy(float)
        b = grupos(g.okr_group_id.fillna(-1).to_numpy())
        a0, e0 = zona(row, b)
        p = prov.get(row.quipu_id)
        filas.append({"quipu_id": row.quipu_id, "record_index": row.record_index, "fuente": row.fuente,
                      "variante": row.variante, "cuerdas": f"{a0 + 1}-{e0}",
                      "zona": row.grupos or "ficha completa", "provenance": p,
                      "costa": bool(p and COSTA.search(str(p))), **evaluar(v, c, s, b, a0, e0)})
    R = pd.DataFrame(filas)
    agg = R.groupby(["quipu_id", "record_index", "cuerdas"])[["fuente", "variante"]].agg(
        lambda x: "/".join(sorted(set("/".join(x).split("/")))))
    R = R.drop(columns=["fuente", "variante"]).drop_duplicates(["quipu_id", "record_index", "cuerdas"])
    R = R.merge(agg.reset_index(), on=["quipu_id", "record_index", "cuerdas"])
    R = R.sort_values(["criterios_cumplidos", "C2_proporciones", "faltantes_zona"],
                                        ascending=[False, False, True])
    R.insert(0, "orden", range(1, len(R) + 1))
    R.to_csv(OUT / "puntajes.csv", index=False)

    # controles de Puruchuco: los datos del corpus reproducen las sumas publicadas
    def ficha(q):
        return corpus[(corpus.quipu_id == q) & (corpus.record_index == 1)]   # regla 2: quipu_id + record_index

    def tot(q):
        """Regla 1 (NULL != 0): si falta algún valor, la suma total NO se conoce."""
        x = ficha(q).total_value
        return x.sum(min_count=1), int(x.isna().sum())

    def tiene(q, x):
        return bool((ficha(q).total_value == x).any())

    s292, nulos292 = tot("QU0292")
    filas_ctrl += [
        {"control": "UR68 = QU0292 suma ≈ 3.500 (Urton & Brezine 2007 p. 373)", "quipu_id": "QU0292",
         "valor": f"{int(s292)} conocidos + {nulos292} cuerdas sin valor",
         "pasa": (eq(s292, 3500, 0.01) if nulos292 == 0 else None)},
        {"control": "UR67 = QU0291 contiene 2.904 y 161 (p. 368)", "quipu_id": "QU0291",
         "valor": f"{tiene('QU0291', 2904)}/{tiene('QU0291', 161)}",
         "pasa": tiene("QU0291", 2904) and tiene("QU0291", 161)},
    ]
    for q in ["QU0287", "QU0297", "QU0292", "QU0291", "QU0290", "QU0288"]:
        g = corpus[(corpus.quipu_id == q) & (corpus.record_index == 1)]
        v, c = g.total_value.to_numpy(float), g.color_pattern.fillna("").to_numpy()
        b = grupos(g.okr_group_id.fillna(-1).to_numpy())
        r = evaluar(v, c, g.group_spacing_cm.to_numpy(float), b, 0, len(v))
        filas_ctrl.append({"control": f"Puruchuco {q} (ficha completa)", "quipu_id": q, **r,
                           "esperado": "archivo contable de costa: C4 y C3 plausibles; C6 no"})
    pd.DataFrame(filas_ctrl).to_csv(OUT / "controles.csv", index=False)

    cols = ["orden", "quipu_id", "zona", "cuerdas", "zona_cuerdas", "fuente", "costa", "criterios_cumplidos", "C1_unidad", "unidad",
            "C2_proporciones", "C2_detalle", "C3_particion", "pares_iguales", "C4_cuerda_suma",
            "C5_contraste", "faltantes_zona", "no_evaluable"]
    pd.set_option("display.width", 250)
    print(R[cols].head(15).to_string(index=False))
    print("\nControles:")
    print(pd.DataFrame(filas_ctrl)[["control", "C1_unidad", "unidad", "C2_proporciones", "C3_particion",
                                    "C4_cuerda_suma", "C5_contraste", "C6_cierre_reportado",
                                    "valor", "pasa"]].to_string(index=False))


if __name__ == "__main__":
    main()
