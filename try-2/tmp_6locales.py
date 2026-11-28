"""TEMPORAL: ¿se pueden capturar las '6 categorías locales' de QU1001 en el corpus Medium?

Observación en QU1001: las 6 categorías locales (cuerdas 7-21) son exactamente
6 tramos seguidos de color que alternan dos colores:
    AB x4 | W x2 | AB x1 | W x4 | AB x1 | W x3
Así los cortes NO se eligen (no hay combinatoria): salen de los cambios de color.

Patrón buscado en cada ficha (cuerdas nivel 1, en orden):
    6 tramos de color consecutivos que alternan exactamente 2 colores (A B A B A B),
    con al menos 2 cuerdas ANTES (bloque estatal) y tramos de <= MAX_RUN cuerdas.
Para cada hallazgo se mide además el parecido de las sumas por tramo con QU1001
(solo si todos los valores del tramo son conocidos: NULL != 0).
Control: se barajan las cuerdas de cada ficha (valor y color juntos) y se cuenta
cuántas fichas muestran el patrón por azar.

Uso (desde la raíz del repo):
    python try-2/tmp_6locales.py
"""
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
SEED, N_PERM = 42, 200
MAX_RUN = 6          # en QU1001 el tramo más largo tiene 4 cuerdas
MIN_ANTES = 2        # cuerdas previas para el bloque estatal

SQL = """SELECT quipu_id, record_index, recorded_order, total_value, color_pattern
         FROM cord WHERE okr_level = 1 ORDER BY quipu_id, record_index, recorded_order"""


def runs(colors):
    """Tramos de color: lista de (color, inicio, largo)."""
    out, s = [], 0
    for i in range(1, len(colors) + 1):
        if i == len(colors) or colors[i] != colors[s]:
            out.append((colors[s], s, i - s))
            s = i
    return out


def find_pattern(v, colors):
    """Devuelve todos los hallazgos del patrón de 6 tramos alternantes."""
    R = runs(colors)
    found = []
    for j in range(len(R) - 5):
        w = R[j:j + 6]
        a, b = w[0][0], w[1][0]
        if not a or not b or a == b:          # color vacío no cuenta
            continue
        if any(w[k][0] != (a if k % 2 == 0 else b) for k in range(6)):
            continue
        if w[0][1] < MIN_ANTES or any(L > MAX_RUN for _, _, L in w):
            continue
        start, end = w[0][1], w[5][1] + w[5][2]
        sums = [v[s:s + L] for _, s, L in w]
        complete = all(not np.isnan(x).any() for x in sums)
        found.append({"inicio": start + 1, "fin": end, "colores": f"{a}/{b}",
                      "tamaños": [L for _, _, L in w],
                      "sumas": [float(x.sum()) for x in sums] if complete else None})
    return found


def prop_sim(sums, ref):
    """1 - distancia L1/2 entre proporciones (1 = idénticas)."""
    s, r = np.array(sums), np.array(ref)
    if s.sum() <= 0:
        return np.nan
    return 1 - 0.5 * np.abs(s / s.sum() - r / r.sum()).sum()


def size_sim(sizes, ref):
    s, r = np.array(sizes, float), np.array(ref, float)
    return 1 - 0.5 * np.abs(s / s.sum() - r / r.sum()).sum()


def main():
    con = lambda p: pd.read_sql(SQL, sqlite3.connect(DATA / p))
    H = con("huanuco/quipus.sqlite")
    hv, hc = H.total_value.to_numpy(float), H.color_pattern.fillna("").to_numpy()
    ref = find_pattern(hv, hc)
    print("QU1001 ->", ref)
    ref = next(f for f in ref if f["inicio"] == 7)  # las 6 categorías: cuerdas 7-21
    REF_SUMS, REF_SIZES = ref["sumas"], ref["tamaños"]

    corpus = con("medium/quipus.sqlite")
    corpus = corpus[corpus.quipu_id != "QU1001"]
    fichas = [(k, g.total_value.to_numpy(float), g.color_pattern.fillna("").to_numpy())
              for k, g in corpus.groupby(["quipu_id", "record_index"]) if len(g) >= 8]

    rows = []
    for (q, r), v, c in fichas:
        for f in find_pattern(v, c):
            f.update(quipu_id=q, record_index=r, n_cuerdas=len(v),
                     sim_tamaños=round(size_sim(f["tamaños"], REF_SIZES), 3),
                     sim_sumas=round(prop_sim(f["sumas"], REF_SUMS), 3) if f["sumas"] else np.nan)
            rows.append(f)
    D = pd.DataFrame(rows)
    real = D.quipu_id.nunique() if len(D) else 0
    print(f"\nFichas evaluadas (>=8 cuerdas): {len(fichas)}")
    print(f"Fichas con el patrón de 6 tramos alternantes: {real} "
          f"({len(D)} hallazgos)")
    if len(D):
        D["sim_total"] = D[["sim_tamaños", "sim_sumas"]].mean(axis=1, skipna=False)
        cols = ["quipu_id", "n_cuerdas", "inicio", "fin", "colores", "tamaños",
                "sumas", "sim_tamaños", "sim_sumas", "sim_total"]
        D = D.sort_values(["sim_total", "sim_tamaños"], ascending=False)
        print("\nMejores hallazgos (QU1001: tamaños", REF_SIZES, "sumas", REF_SUMS, "):")
        print(D[cols].head(20).to_string(index=False))
        print("\nPares de colores más comunes:", D.colores.value_counts().head(8).to_dict())
        D[cols].to_csv(Path(__file__).parent / "out" / "tmp_6locales.csv", index=False)

    # control: ¿cuántas fichas lo muestran si se baraja el orden?
    rng = np.random.default_rng(SEED)
    null = []
    for _ in range(N_PERM):
        n = 0
        for _, v, c in fichas:
            p = rng.permutation(len(v))
            n += bool(find_pattern(v[p], c[p]))
        null.append(n)
    null = np.array(null)
    p = (1 + (null >= real).sum()) / (1 + N_PERM)
    print(f"\nControl ({N_PERM} barajados, semilla {SEED}): fichas con patrón por azar "
          f"= {null.mean():.1f} ± {null.std():.1f} (rango {null.min()}-{null.max()}); "
          f"real = {real}; p = {p:.3f}")

    # control estricto: patrón + tamaños parecidos a QU1001 (4,2,1,4,1,3)
    TH = 0.85
    strict = lambda v, c: any(size_sim(f["tamaños"], REF_SIZES) >= TH for f in find_pattern(v, c))
    real_s = sum(strict(v, c) for _, v, c in fichas)
    null_s = np.array([sum(strict(v[p], c[p]) for _, v, c in fichas
                           for p in [rng.permutation(len(v))]) for _ in range(N_PERM)])
    p_s = (1 + (null_s >= real_s).sum()) / (1 + N_PERM)
    print(f"Estricto (sim_tamaños >= {TH}): real = {real_s}; azar = {null_s.mean():.1f} "
          f"± {null_s.std():.1f}; p = {p_s:.3f}")
    if len(D):
        S = D[D.sim_tamaños >= TH]
        print(S[cols].head(15).to_string(index=False))

    # ------------------------------------------------------------------ COLOR + VALOR
    # El color solo marca DÓNDE cambia la categoría; el valor dice SI el contenido se
    # parece. Exigimos las dos cosas (umbrales fijados antes de mirar resultados):
    #   - 6 tramos alternantes (color)                      -> separador
    #   - todos los valores del tramo conocidos (NULL != 0)
    #   - proporciones de las sumas parecidas a QU1001      -> sim_sumas >= TH_SUM
    #     (360:440:240:180:40:120, escala libre: 120 o 12 da igual)
    #   - tamaños parecidos a 4-2-1-4-1-3                   -> sim_tamaños >= TH_SIZE
    #   - bonus informativo: repetición interna a-b-a-b (120,60,120,60) en algún tramo
    TH_SUM, TH_SIZE = 0.80, 0.75
    print(f"\n=== COLOR + VALOR (sim_sumas >= {TH_SUM} y sim_tamaños >= {TH_SIZE}) ===")
    print(f"Plantilla QU1001: tamaños {REF_SIZES}, sumas {REF_SUMS}")

    def abab(v, f):
        s = f["inicio"] - 1
        for L, off in zip(f["tamaños"], np.cumsum([0] + f["tamaños"][:-1])):
            x = v[s + off: s + off + L]
            if L >= 4 and x[0] == x[2] and x[1] == x[3] and x[0] != x[1]:
                return True
        return False

    def hits(v, c):
        out = []
        for f in find_pattern(v, c):
            if f["sumas"] is None:
                continue
            ss, sz = prop_sim(f["sumas"], REF_SUMS), size_sim(f["tamaños"], REF_SIZES)
            if ss >= TH_SUM and sz >= TH_SIZE:
                out.append({**f, "sim_sumas": round(ss, 3), "sim_tamaños": round(sz, 3),
                            "abab": abab(v, f)})
        return out

    # chequeo: QU1001 debe pasar su propio filtro
    print("QU1001 pasa el filtro:", bool(hits(hv, hc)))

    rows = [{**h, "quipu_id": q, "n_cuerdas": len(v)}
            for (q, r), v, c in fichas for h in hits(v, c)]
    V = pd.DataFrame(rows)
    real_v = V.quipu_id.nunique() if len(V) else 0
    null_v = []
    for _ in range(N_PERM):
        n = 0
        for _, v, c in fichas:
            p = rng.permutation(len(v))
            n += bool(hits(v[p], c[p]))
        null_v.append(n)
    null_v = np.array(null_v)
    p_v = (1 + (null_v >= real_v).sum()) / (1 + N_PERM)
    print(f"Fichas reales que cumplen: {real_v}   azar: {null_v.mean():.1f} ± {null_v.std():.1f} "
          f"(rango {null_v.min()}-{null_v.max()})   p = {p_v:.3f}")
    if len(V):
        V["score"] = (V.sim_sumas + V.sim_tamaños) / 2
        V = V.sort_values("score", ascending=False).drop_duplicates("quipu_id")
        vc = ["quipu_id", "n_cuerdas", "inicio", "fin", "colores", "tamaños", "sumas",
              "sim_sumas", "sim_tamaños", "abab", "score"]
        print(V[vc].to_string(index=False))
        V[vc].to_csv(Path(__file__).parent / "out" / "tmp_6locales_color_valor.csv", index=False)

        # p por ficha: ¿el hallazgo depende del orden de ESA ficha?
        print("\np por ficha (1000 barajados de esa ficha):")
        idx = {q: (v, c) for (q, r), v, c in fichas}
        for q in V.quipu_id:
            v, c = idx[q]
            k = sum(bool(hits(v[p], c[p])) for p in (rng.permutation(len(v)) for _ in range(1000)))
            print(f"  {q}: aparece en {k}/1000 barajados -> p = {(1 + k) / 1001:.3f}")


if __name__ == "__main__":
    main()
