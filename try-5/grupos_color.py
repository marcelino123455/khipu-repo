"""try-5: idea simple, en 3 pasos, sobre la zona de las 6 categorías locales de Huánuco.

  Paso 1  ESPACIADO: cortar la ficha en grupos (okr_group_id).
  Paso 2  COLOR: dentro de cada grupo, cortar donde cambia el color -> tramos.
  Paso 3  VALOR: patrón de cada tramo (ABAB, AAA, ...).

Huánuco (G3+G4):  [AB×4][W×2] ┊ [AB×1][W×4][AB×1][W×3]  -> 6 tramos que alternan 2 colores.

Niveles de parecido (cada uno exige el anterior):
  N1  1 o 2 grupos seguidos con 5-7 tramos de color que alternan 2 colores (A B A B ...)
  N2  exactamente 6 tramos (como Huánuco)
  N3  NO es una tabla repetida: la misma secuencia de colores no reaparece en otro grupo
  N4  al menos un tramo con repetición interna (AA, AAA, ABAB) con valores conocidos >= 10

Control: se barajan las cuerdas (valor + color juntos) manteniendo los grupos, N_PERM
veces con semilla fija, y se cuenta cuántas fichas cumplen cada nivel por azar.

Uso (desde la raíz del repo):  python try-5/grupos_color.py
"""
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "data"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)
SEED, N_PERM, MIN_VAL = 2026, 200, 10

SQL = """SELECT quipu_id, record_index, recorded_order, total_value, color_pattern, okr_group_id
         FROM cord WHERE okr_level = 1 ORDER BY quipu_id, record_index, recorded_order"""


def bounds(gid):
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


def patron(x):
    m = {}
    return "".join("?" if np.isnan(a) else m.setdefault(a, "ABCDEFGHIJ"[min(len(m), 9)]) for a in x)


def interna(x):
    """AA, AAA, ABAB... con valores conocidos >= MIN_VAL."""
    if len(x) < 2 or np.isnan(x).any() or x.min() < MIN_VAL:
        return False
    return len(set(x)) < len(x)


def evaluar(v, c, b):
    """Devuelve el mejor nivel alcanzado (0-4) y el detalle del hallazgo."""
    seq_grupo = [tuple(c[s] for s, _ in tramos(c, a, e)) for a, e in b]
    best = (0, None)
    for k in (1, 2):
        for j in range(len(b) - k + 1):
            T = [t for a, e in b[j:j + k] for t in tramos(c, a, e)]
            cols = [c[s] for s, _ in T]
            if not (5 <= len(T) <= 7):
                continue
            A, B = cols[0], cols[1]
            if not A or not B or A == B or any(cols[i] != (A if i % 2 == 0 else B) for i in range(len(T))):
                continue
            nivel = 1
            if len(T) == 6:
                nivel = 2
                propios = set(seq_grupo[j:j + k])
                otros = [s for i, s in enumerate(seq_grupo) if not j <= i < j + k]
                if not any(s in otros for s in propios):
                    nivel = 3
                    if any(interna(v[s:e]) for s, e in T):
                        nivel = 4
            if nivel > best[0]:
                best = (nivel, {"grupos": f"G{j + 1}" + (f"+G{j + 2}" if k == 2 else ""),
                                "colores": f"{A}/{B}",
                                "tamaños": "-".join(str(e - s) for s, e in T),
                                "patrones": " | ".join(patron(v[s:e]) for s, e in T),
                                "valores": " | ".join(" ".join("?" if np.isnan(t) else str(int(t))
                                                               for t in v[s:e]) for s, e in T)})
    return best


def main():
    load = lambda db: pd.read_sql(SQL, sqlite3.connect(DATA / db))
    H = load("huanuco/quipus.sqlite")
    sp = pd.read_csv(DATA / "huanuco/model_group_spacing.csv", encoding="utf-8-sig")
    hb = [(int(a) - 1, int(b)) for a, b in zip(sp.first_order, sp.last_order)]
    hn, hd = evaluar(H.total_value.to_numpy(float), H.color_pattern.fillna("").to_numpy(), hb)
    print(f"QU1001 (control): nivel {hn}  {hd}")

    corpus = load("medium/quipus.sqlite")
    corpus = corpus[corpus.quipu_id != "QU1001"]
    fichas, rows = [], []
    for (q, ri), g in corpus.groupby(["quipu_id", "record_index"], sort=False):
        v, c = g.total_value.to_numpy(float), g.color_pattern.fillna("").to_numpy()
        b = bounds(g.okr_group_id.fillna(-1).to_numpy())
        fichas.append((v, c, b))
        n, d = evaluar(v, c, b)
        if n:
            rows.append({"quipu_id": q, "record_index": ri, "n_cuerdas": len(v), "nivel": n, **d})
    R = pd.DataFrame(rows).sort_values(["nivel", "quipu_id"], ascending=[False, True])
    R.to_csv(OUT / "hallazgos.csv", index=False)
    real = [(R.nivel >= k).sum() for k in range(1, 5)]

    rng = np.random.default_rng(SEED)
    null = np.zeros((N_PERM, 4), int)
    for p in range(N_PERM):
        for v, c, b in fichas:
            o = rng.permutation(len(v))
            n, _ = evaluar(v[o], c[o], b)
            null[p, :n] += 1
    print(f"\nFichas del corpus: {len(fichas)}   (barajado: {N_PERM} veces, semilla {SEED})")
    nombres = ["N1 5-7 tramos alternantes en 1-2 grupos", "N2 exactamente 6 tramos",
               "N3 no es tabla repetida", "N4 + repetición interna (AA/AAA/ABAB, >=10)"]
    res = []
    for k in range(4):
        pv = (1 + (null[:, k] >= real[k]).sum()) / (1 + N_PERM)
        res.append({"nivel": nombres[k], "real": int(real[k]), "azar_media": round(null[:, k].mean(), 1),
                    "azar_max": int(null[:, k].max()), "p": round(pv, 3)})
    T = pd.DataFrame(res)
    T.to_csv(OUT / "resumen.csv", index=False)
    print(T.to_string(index=False))
    print("\nHallazgos de nivel >= 3:")
    print(R[R.nivel >= 3].to_string(index=False))


if __name__ == "__main__":
    main()
