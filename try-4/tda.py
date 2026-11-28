"""try-4: Análisis Topológico de Datos (TDA) de los quipus vs. Huánuco (QU1001).

Idea: en vez de reglas escritas a mano, describimos la FORMA de cada quipu con homología
persistente y comparamos esa forma con la de Huánuco.

Unidad: ficha = (quipu_id, record_index), cuerdas de nivel 1 en recorded_order.
Valor: x = log1p(valor) / max  -> escala libre (120:60 pesa igual que 12:6).
NULL != 0: las cuerdas sin valor NO se imputan; la ficha exige cobertura >= MIN_COV
y la señal de valores usa solo las conocidas (se reporta la cobertura).

Tres "lentes" topológicas (cada una da un diagrama de persistencia):
  D1  Picos (H0 de superniveles de la secuencia x): cada cuerda grande que domina a sus
      vecinas nace como componente; su persistencia = cuánto sobresale.
      Huánuco: 400/400 al inicio, 400 en G3, 240 en G4, 500/500 al final.
  D2  Periodicidad (H1 de la incrustación por ventanas deslizantes, Takens, d = 4):
      un motivo que se repite (120 60 120 60) o una tabla que se repite por grupos
      (QU0150, QU0256) forma un CICLO en el espacio de ventanas -> barra H1 larga.
  D3  Bloques (H0 de Vietoris-Rips sobre la nube de cuerdas): cada cuerda es un punto
      (posición, valor, grupo por ESPACIADO, tramo de COLOR); H0 mide cómo se
      aglomeran las cuerdas en bloques (posición > valor > color, como pidió el jurado).

Atributos (vector por ficha, 12): resúmenes de cada diagrama (n.º de barras relevantes,
persistencia total/máxima, entropía de persistencia) -> ver attrs().

Algoritmos:
  1. Distancia de Wasserstein entre diagramas ficha vs. Huánuco (D1 + D2 + D3) -> ranking.
  2. KMeans (k por silhouette) sobre los atributos estandarizados + PCA para el mapa;
     ¿en qué cluster cae Huánuco y quién lo acompaña?
  3. Permutación (cuerdas barajadas con valor+color juntos, tamaños de grupo fijos,
     semilla fija) para el top: p = P(dist barajada <= dist real); BH.

Uso (desde la raíz del repo):  python try-4/tda.py
"""
import sqlite3
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from persim import wasserstein
from ripser import ripser
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "data"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

SEED, N_PERM, TOP = 2026, 199, 25
MIN_CORDS, MAX_CORDS, MIN_COV = 8, 120, 0.8
SW_DIM = 4          # ventana = 4 cuerdas (largo del motivo ABAB de los extractores)
EPS = 0.05          # barras más cortas que esto son ruido

SQL = """SELECT quipu_id, record_index, recorded_order, total_value, color_pattern, okr_group_id
         FROM cord WHERE okr_level = 1 ORDER BY quipu_id, record_index, recorded_order"""


# ------------------------------------------------------------------ utilidades
def runs_id(labels):
    """Índice de tramo contiguo (cambia cuando cambia la etiqueta)."""
    out, k = np.zeros(len(labels), int), 0
    for i in range(1, len(labels)):
        k += labels[i] != labels[i - 1]
        out[i] = k
    return out


def superlevel_h0(x):
    """H0 de superniveles de una secuencia 1D (picos). Union-find, regla del mayor."""
    n = len(x)
    order = np.argsort(-x)
    parent, birth, active, pairs = np.arange(n), x.copy(), np.zeros(n, bool), []

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in order:
        active[i] = True
        for j in (i - 1, i + 1):
            if 0 <= j < n and active[j]:
                a, b = find(i), find(j)
                if a == b:
                    continue
                young, old = (a, b) if birth[a] < birth[b] else (b, a)
                if birth[young] > x[i]:
                    pairs.append((birth[young], x[i]))
                parent[young] = old
    pairs.append((x.max(), 0.0))                   # el pico global muere en 0
    d = np.array(pairs, float)
    return np.c_[-d[:, 0], -d[:, 1]]               # como sublevel de -x (birth < death)


def sliding_window(x, d=SW_DIM):
    return np.array([x[i:i + d] for i in range(len(x) - d + 1)])


def finite(dgm):
    return dgm[np.isfinite(dgm[:, 1])] if len(dgm) else np.zeros((0, 2))


def diagrams(v, colors, gid):
    """v: valores (NaN permitido), colors, gid: grupo por espaciado. -> D1, D2, D3."""
    known = ~np.isnan(v)
    x = np.log1p(v[known])
    x = x / x.max() if x.max() > 0 else x
    D1 = superlevel_h0(x)
    sw = sliding_window(x)
    D2 = finite(ripser(sw, maxdim=1)["dgms"][1]) if len(sw) >= 4 else np.zeros((0, 2))
    n = len(v)
    g = runs_id(gid)[known]
    c = runs_id(colors)[known]
    cloud = np.c_[np.arange(n)[known] / max(n - 1, 1), x,
                  g / max(g.max(), 1), c / max(c.max(), 1)]
    D3 = finite(ripser(cloud, maxdim=0)["dgms"][0])
    return D1, D2, D3


def pers(d):
    return d[:, 1] - d[:, 0] if len(d) else np.zeros(0)


def entropy(p):
    p = p[p > 0]
    if len(p) == 0:
        return 0.0
    q = p / p.sum()
    return float(-(q * np.log(q)).sum())


def attrs(D):
    """12 atributos topológicos (4 por diagrama)."""
    out = {}
    for name, d in zip(["picos", "period", "bloques"], D):
        p = pers(d)
        out[f"{name}_n"] = int((p > EPS).sum())
        out[f"{name}_total"] = float(p.sum())
        out[f"{name}_max"] = float(p.max()) if len(p) else 0.0
        out[f"{name}_entropia"] = entropy(p)
    return out


def dist(DA, DB):
    """Suma de Wasserstein por lente (cada diagrama normalizado a [0,1] por construcción)."""
    return float(sum(wasserstein(a, b) if len(a) or len(b) else 0.0 for a, b in zip(DA, DB)))


def bh(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    q = p[o] * len(p) / np.arange(1, len(p) + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    r = np.empty_like(q)
    r[o] = np.minimum(q, 1)
    return r


def shuffle_keep_groups(v, c, rng):
    p = rng.permutation(len(v))
    return v[p], c[p]


# ------------------------------------------------------------------ main
def main():
    load = lambda db: pd.read_sql(SQL, sqlite3.connect(DATA / db))
    H = load("huanuco/quipus.sqlite")
    sp = pd.read_csv(DATA / "huanuco/model_group_spacing.csv", encoding="utf-8-sig")
    hg = np.zeros(len(H), int)
    for k, (a, b) in enumerate(zip(sp.first_order, sp.last_order)):
        hg[int(a) - 1:int(b)] = k
    hv, hc = H.total_value.to_numpy(float), H.color_pattern.fillna("").to_numpy()
    DH = diagrams(hv, hc, hg)
    print("QU1001:", {k: round(v, 3) for k, v in attrs(DH).items()})

    corpus = load("medium/quipus.sqlite")
    corpus = corpus[corpus.quipu_id != "QU1001"]
    rows, fichas, fuera = [], {}, []
    for (q, ri), g in corpus.groupby(["quipu_id", "record_index"], sort=False):
        v = g.total_value.to_numpy(float)
        cov = float((~np.isnan(v)).mean())
        motivo = ("pocas cuerdas" if len(v) < MIN_CORDS else "demasiadas cuerdas (otra escala)"
                  if len(v) > MAX_CORDS else f"cobertura de valor {cov:.2f} < {MIN_COV}"
                  if cov < MIN_COV else "")
        if motivo:
            fuera.append({"quipu_id": q, "record_index": ri, "n_cuerdas": len(v), "motivo": motivo})
            continue
        c = g.color_pattern.fillna("").to_numpy()
        gid = g.okr_group_id.fillna(-1).to_numpy()
        D = diagrams(v, c, gid)
        fichas[(q, ri)] = (v, c, gid)
        rows.append({"quipu_id": q, "record_index": ri, "n_cuerdas": len(v),
                     "cobertura": round(cov, 3), "dist_huanuco": dist(D, DH), **attrs(D)})
    R = pd.DataFrame(rows).sort_values("dist_huanuco").reset_index(drop=True)
    pd.DataFrame(fuera).to_csv(OUT / "no_evaluables.csv", index=False)
    print(f"evaluables: {len(R)}  ·  fuera: {len(fuera)}")

    # ---- clustering sobre atributos topológicos
    A = [c for c in R.columns if c.split("_")[0] in ("picos", "period", "bloques")]
    allX = pd.concat([R[A], pd.DataFrame([attrs(DH)])[A]], ignore_index=True).to_numpy(float)
    Z = (allX - allX.mean(0)) / (allX.std(0) + 1e-9)
    best = max(range(3, 9), key=lambda k: silhouette_score(
        Z, KMeans(k, n_init=10, random_state=SEED).fit_predict(Z)))
    lab = KMeans(best, n_init=10, random_state=SEED).fit_predict(Z)
    R["cluster"] = lab[:-1]
    ch = lab[-1]
    print(f"KMeans k={best} (silhouette); Huánuco en cluster {ch} "
          f"con {int((R.cluster == ch).sum())} fichas")

    # ---- permutaciones en el top
    rng = np.random.default_rng(SEED)
    R["p"] = np.nan
    for i in range(min(TOP, len(R))):
        q, ri = R.quipu_id[i], R.record_index[i]
        v, c, gid = fichas[(q, ri)]
        real = R.dist_huanuco[i]
        k = 0
        for _ in range(N_PERM):
            vp, cp = shuffle_keep_groups(v, c, rng)
            k += dist(diagrams(vp, cp, gid), DH) <= real
        R.loc[i, "p"] = (1 + k) / (1 + N_PERM)
    top = R.head(TOP).copy()
    top["q_bh"] = bh(top.p)
    R.loc[top.index, "q_bh"] = top.q_bh
    R.to_csv(OUT / "ranking.csv", index=False)
    cols = ["quipu_id", "n_cuerdas", "cobertura", "dist_huanuco", "picos_n", "period_max",
            "bloques_n", "cluster", "p", "q_bh"]
    print(top[cols].round(3).to_string(index=False))

    # ---- figuras
    pcs = PCA(2, random_state=SEED).fit_transform(Z)
    fig, ax = plt.subplots(figsize=(8, 6))
    sc = ax.scatter(pcs[:-1, 0], pcs[:-1, 1], c=lab[:-1], cmap="tab10", s=14, alpha=.6)
    ax.scatter(*pcs[-1], marker="*", s=400, c="red", edgecolor="k", label="QU1001 Huánuco")
    for i in range(5):
        ax.annotate(R.quipu_id[i], pcs[i], fontsize=8)
    ax.set_title("Mapa topológico del corpus (PCA de 12 atributos TDA)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT / "mapa_tda.png", dpi=120)

    fig, axes = plt.subplots(3, 3, figsize=(13, 11))
    names = ["D1 picos (H0 superniveles)", "D2 periodicidad (H1 ventanas)", "D3 bloques (H0 Rips)"]
    for row, (title, (v, c, gid)) in enumerate(
            [("QU1001 Huánuco", (hv, hc, hg))] +
            [(R.quipu_id[i], fichas[(R.quipu_id[i], R.record_index[i])]) for i in range(2)]):
        for col, d in enumerate(diagrams(v, c, gid)):
            ax = axes[row, col]
            ax.scatter(d[:, 0], d[:, 1], s=18) if len(d) else None
            lim = [min(0, d.min()) if len(d) else 0, max(1, d.max()) if len(d) else 1]
            ax.plot(lim, lim, "k--", lw=.7)
            ax.set_title(f"{title} · {names[col]}", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "diagramas.png", dpi=110)
    print("->", OUT)


if __name__ == "__main__":
    main()
