"""try-2 (v2): firma de Huánuco -> features -> clustering -> árbol de reglas -> ranking -> permutaciones.

Uso (desde la raíz del repo):
    python try-2/pipeline.py
Salidas en try-2/out/.

Reglas de datos: NULL != 0 (no se imputa), orden por recorded_order,
una ficha = (quipu_id, record_index), QU1001 es referencia y no candidato.

Cambios v2 (tras analizar v1):
  - cierre_grande con log1p (dominaba la distancia).
  - Una feature faltante ya no descarta la ficha: distancia sobre las features
    disponibles (mín. MIN_FEATS) y se reporta cuáles faltaron.
  - balance (no discriminaba: mediana 0.97) -> balance_cuerpo: equilibrio de las
    dos mitades SIN las 2 cuerdas de cierre (QU1001: G1+G2=1500 vs G3+G4+G5=1528),
    + cierre_frac: peso del cierre en el total (QU1001: 1000/4028 = 0.25).
  - log_n_cuerdas: el tamaño cuenta (QU0413 tenía 395 cuerdas vs 26).
  - k del clustering elegido por silhouette; corrección Benjamini-Hochberg.
"""
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

import sys

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "data"
# Referencia: "completa" = ficha QU1001 tal cual; "depurada" = sin G5 (cuerdas 22-24:
# 68, 40, 40), las cuerdas residuales que no entran en las sumas (diagrama de Alejo Rojas).
REF = sys.argv[1] if len(sys.argv) > 1 else "completa"
assert REF in ("completa", "depurada"), "uso: pipeline.py [completa|depurada]"
OUT = ROOT / "out" / REF
OUT.mkdir(parents=True, exist_ok=True)
SEED = 42
N_PERM = 1000
N_TOP_PERM = 30
MIN_CORDS = 8   # menos cuerdas no permiten cuerpo en dos bloques + cierre
ALPHA = 0.05

ORDER_FEATS = ["balance_cuerpo", "cierre_frac", "cierre_sim", "cierre_grande",
               "pares", "series_color"]
FEATS = ORDER_FEATS + ["cobertura_valor", "mottled", "log_n_cuerdas"]
MIN_FEATS = len(FEATS) - 3  # cuántas features debe tener una ficha para rankearla
# n_grupos y cv_espaciado se guardan como info: QU1001 no trae okr_group_id

SQL = """SELECT quipu_id, record_index, recorded_order, total_value, color_pattern,
                okr_group_id, group_spacing_cm
         FROM cord WHERE okr_level = 1
         ORDER BY quipu_id, record_index, recorded_order"""


def load(db):
    return pd.read_sql(SQL, sqlite3.connect(db))


# ---------------------------------------------------------------- features
def split_balance(v):
    """Mejor corte contiguo en dos bloques (>=2 cuerdas cada uno), sobre valores conocidos.
    Si un bloque tiene faltantes, la suma es parcial: se refleja en cobertura_valor."""
    if (~np.isnan(v)).sum() < 4:
        return np.nan
    x = np.where(np.isnan(v), 0.0, v)  # solo para sumar lo conocido, no es imputación
    tot = x.sum()
    if tot <= 0 or len(x) < 4:
        return np.nan
    c = np.cumsum(x)[1:-2]
    return float((1 - np.abs(2 * c - tot) / tot).max())


def color_runs(colors):
    """Fracción de cuerdas dentro de una serie de >=3 colores iguales seguidos."""
    if len(colors) < 3:
        return np.nan
    run, inrun = 1, np.zeros(len(colors), bool)
    for i in range(1, len(colors)):
        run = run + 1 if colors[i] == colors[i - 1] and colors[i] else 1
        if run >= 3:
            inrun[i - run + 1: i + 1] = True
    return inrun.mean()


def order_features(v, colors):
    """Features que dependen del orden (las que se permutan)."""
    f = {"balance_cuerpo": split_balance(v[:-2])}
    a, b = v[-2], v[-1]
    if np.isnan(a) or np.isnan(b):
        f["cierre_sim"] = f["cierre_grande"] = f["cierre_frac"] = np.nan
    else:
        med = np.nanmedian(v[:-2]) if (~np.isnan(v[:-2])).any() else np.nan
        tot = np.nansum(v)
        f["cierre_sim"] = 1 - abs(a - b) / max(a, b, 1)
        f["cierre_grande"] = np.log1p(min(a, b) / med) if med and med > 0 else np.nan
        f["cierre_frac"] = (a + b) / tot if tot > 0 else np.nan
    both = ~np.isnan(v[:-1]) & ~np.isnan(v[1:])
    eq = both & (v[:-1] == v[1:]) & (v[:-1] > 0)
    f["pares"] = eq.sum() / both.sum() if both.sum() else np.nan
    f["series_color"] = color_runs(colors)
    return f


def ficha_features(g):
    v = g["total_value"].to_numpy(dtype=float)
    colors = g["color_pattern"].fillna("").to_numpy()
    f = order_features(v, colors)
    f["n_cuerdas"] = len(v)
    f["log_n_cuerdas"] = np.log(len(v))
    f["cobertura_valor"] = float((~np.isnan(v)).mean())
    f["mottled"] = float(np.mean([":" in c for c in colors]))
    grp = g.drop_duplicates("okr_group_id")  # espaciado: una vez por grupo
    f["n_grupos"] = g["okr_group_id"].nunique()
    sp = grp["group_spacing_cm"].dropna()
    f["cv_espaciado"] = sp.std() / sp.mean() if len(sp) > 1 and sp.mean() > 0 else np.nan
    return f


def build(df):
    rows = []
    for (q, r), g in df.groupby(["quipu_id", "record_index"], sort=False):
        if len(g) >= MIN_CORDS:
            rows.append({"quipu_id": q, "record_index": r, **ficha_features(g)})
    return pd.DataFrame(rows)


def nan_dist(Z, h):
    """Distancia euclídea sobre las features disponibles, reescalada al total de features."""
    d2 = (Z - h) ** 2
    n = (~np.isnan(d2)).sum(axis=1)
    return np.sqrt(np.nansum(d2, axis=1) * Z.shape[1] / np.maximum(n, 1))


def bh(p):
    p = np.asarray(p)
    o = np.argsort(p)
    q = p[o] * len(p) / np.arange(1, len(p) + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty_like(q)
    out[o] = np.minimum(q, 1)
    return out


def main():
    corpus = load(DATA / "medium/quipus.sqlite")
    corpus = corpus[corpus.quipu_id != "QU1001"]
    huanuco = load(DATA / "huanuco/quipus.sqlite")
    if REF == "depurada":
        huanuco = huanuco[~huanuco.recorded_order.between(22, 24)]
    print(f"Referencia: QU1001 {REF} ({len(huanuco)} cuerdas)")

    F = build(corpus)
    H = build(huanuco).iloc[0]
    print("Firma QU1001:\n" + H[FEATS].astype(float).round(3).to_string())

    F["n_feats"] = F[FEATS].notna().sum(axis=1)
    F["faltan"] = F[FEATS].apply(lambda r: ",".join(r.index[r.isna()]), axis=1)
    ok = F.n_feats >= MIN_FEATS
    F[~ok].to_csv(OUT / "no_evaluables.csv", index=False)
    E = F[ok].copy()
    print(f"\nFichas (>= {MIN_CORDS} cuerdas): {len(F)}  rankeables: {len(E)}  "
          f"no evaluables: {(~ok).sum()}  completas: {(E.n_feats == len(FEATS)).sum()}")

    sc = StandardScaler().fit(E[FEATS].to_numpy(float))  # ignora NaN al ajustar
    Z = sc.transform(E[FEATS].to_numpy(float))
    h = sc.transform(H[FEATS].to_numpy(float)[None])[0]

    # 1) clustering sobre fichas completas (sin imputar), k por silhouette
    full = E.n_feats == len(FEATS)
    Zf = Z[full.to_numpy()]
    sil = {k: silhouette_score(Zf, KMeans(k, n_init=20, random_state=SEED).fit_predict(Zf))
           for k in range(3, 11)}
    k = max(sil, key=sil.get)
    km = KMeans(k, n_init=20, random_state=SEED).fit(Zf)
    hc = int(km.predict(h[None])[0])
    C = E[full].copy()
    C["cluster"] = km.labels_
    C["en_genero"] = (C.cluster == hc).astype(int)
    print(f"\nSilhouette: { {k: round(s, 3) for k, s in sil.items()} }")
    print(f"k={k}; tamaños {C.cluster.value_counts().sort_index().to_dict()}; "
          f"QU1001 en cluster {hc} ({C.en_genero.sum()} fichas)")
    E = E.merge(C[["quipu_id", "record_index", "cluster", "en_genero"]],
                on=["quipu_id", "record_index"], how="left")

    # 2) árbol: reglas legibles del género de Huánuco
    dt = DecisionTreeClassifier(max_depth=3, min_samples_leaf=5, random_state=SEED)
    dt.fit(C[FEATS], C.en_genero)
    rules = export_text(dt, feature_names=FEATS)
    imp = pd.Series(dt.feature_importances_, FEATS).sort_values(ascending=False)
    (OUT / "reglas_arbol.txt").write_text(
        f"k={k}, cluster QU1001={hc}\n\n{rules}\nImportancias:\n{imp.round(3).to_string()}\n",
        encoding="utf-8")
    print("\nReglas del árbol:\n" + rules)
    print("Importancias:\n" + imp.round(3).to_string())

    # 3) ranking por distancia a la firma
    E["distancia"] = nan_dist(Z, h)
    E = E.sort_values("distancia").reset_index(drop=True)
    contrib = pd.DataFrame((Z - h) ** 2, columns=FEATS)
    print("\nPeso medio de cada feature en la distancia:\n"
          + (contrib.mean() / contrib.mean().sum()).round(3).sort_values(ascending=False).to_string())

    # 4) permutaciones dentro de cada ficha (valor y color viajan juntos)
    # Ranking principal = fichas completas (el cierre es el rasgo más distintivo de QU1001:
    # sin él la distancia sale artificialmente baja). Las parciales van en lista aparte.
    E["completa"] = E.n_feats == len(FEATS)
    rng = np.random.default_rng(SEED)
    idx = [FEATS.index(c) for c in ORDER_FEATS]
    res, nulls = [], {}
    cand = pd.concat([E[E.completa].head(N_TOP_PERM), E[~E.completa].head(N_TOP_PERM // 3)])
    for _, row in cand.iterrows():
        g = corpus[(corpus.quipu_id == row.quipu_id) & (corpus.record_index == row.record_index)]
        v = g.total_value.to_numpy(float)
        col = g.color_pattern.fillna("").to_numpy()
        base = row[FEATS].to_numpy(float)
        X = np.tile(base, (N_PERM, 1))
        for i in range(N_PERM):
            p = rng.permutation(len(v))
            of = order_features(v[p], col[p])
            X[i, idx] = [of[c] for c in ORDER_FEATS]
        X[:, np.isnan(base)] = np.nan  # mismas features que la ficha real (comparación justa)
        null = nan_dist(sc.transform(X), h)
        nulls[row.quipu_id] = null
        res.append({"quipu_id": row.quipu_id, "record_index": row.record_index,
                    "n_cuerdas": row.n_cuerdas, "distancia": row.distancia,
                    "dist_media_barajado": null.mean(),
                    "p_valor": (1 + (null <= row.distancia).sum()) / (1 + N_PERM),
                    "completa": row.completa, "faltan": row.faltan})
    P = pd.DataFrame(res)
    P["q_bh"] = np.nan
    for c in (True, False):  # BH dentro de cada familia de tests
        m = P.completa == c
        P.loc[m, "q_bh"] = bh(P.loc[m, "p_valor"])
    P["significativo"] = P.q_bh < ALPHA
    P.to_csv(OUT / "permutaciones_top.csv", index=False)
    E.to_csv(OUT / "ranking.csv", index=False)
    print(f"\nTop {N_TOP_PERM} ({N_PERM} permutaciones, semilla {SEED}, BH alfa={ALPHA}):")
    for c, name in ((True, "COMPLETAS (ranking principal)"), (False, "PARCIALES (falta cierre)")):
        print(f"\n== {name} ==")
        print(P[P.completa == c].drop(columns=["record_index", "completa"])
              .round(3).to_string(index=False))

    # 5) figura: distancia real vs distribución barajada (top 6 completas significativas)
    show = P[P.significativo & P.completa].head(6)
    if len(show):
        fig, axs = plt.subplots(2, 3, figsize=(12, 6.5))
        for ax, (_, r) in zip(axs.flat, show.iterrows()):
            ax.hist(nulls[r.quipu_id], bins=40, color="#bbb")
            ax.axvline(r.distancia, color="#c0392b", lw=2)
            ax.set_title(f"{r.quipu_id}  q={r.q_bh:.3f}")
        for ax in list(axs.flat)[len(show):]:
            ax.axis("off")
        fig.suptitle("Distancia a QU1001: orden real (rojo) vs 1000 barajados (gris)")
        fig.tight_layout()
        fig.savefig(OUT / "permutaciones.png", dpi=130)


if __name__ == "__main__":
    main()
