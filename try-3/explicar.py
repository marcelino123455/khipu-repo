"""Lámina didáctica: las 3 reglas de try-3, una por fila, Huánuco (referencia depurada,
G1-G4) frente a un candidato. En cada fila solo se pinta lo que mira esa regla; el resto, en gris.
El candidato es el de mayor score entre los que tienen q_bh <= 0,10 y las 3 reglas evaluables
(out/ranking.csv; corre antes arbol.py). El cierre (R4) ya no puntúa: en la costa no se espera.

Uso (desde la raíz del repo):  python try-3/explicar.py
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from arbol import DATA, OUT, MIN_VAL, eq, group_bounds, huanuco, load, rules

GRIS, VERDE, AZUL, NARANJA, ROJO = "#d0d0d0", "#2ca02c", "#1f77b4", "#ff7f0e", "#d62728"
PAL = ["#1f77b4", "#9467bd", "#e377c2", "#17becf"]


def layout(bounds):
    xs, x = [], 0.0
    for a, b in bounds:
        for _ in range(a, b):
            xs.append(x)
            x += 1
        x += 1.5
    return xs, x


def base(ax, v, bounds, col, sums_col=None, show_sums=False):
    xs, xend = layout(bounds)
    vmax = np.nanmax(v)
    ax.plot([-1, xend - .5], [0, 0], color="#6b4a2b", lw=5, solid_capstyle="round")
    for i, (x, val) in enumerate(zip(xs, v)):
        h = 0.5 + 5 * np.sqrt(val / vmax)
        ax.bar(x, -h, width=.7, color=col[i], edgecolor="#555" if col[i] != GRIS else "none")
        if col[i] != GRIS:
            ax.text(x, -h - .2, f"{int(val)}", ha="center", va="top", fontsize=9, fontweight="bold")
    S = [None if np.isnan(v[a:b]).any() else int(v[a:b].sum()) for a, b in bounds]
    if show_sums:
        for gi, (a, b) in enumerate(bounds):
            c = (sums_col or {}).get(gi)
            ax.text((xs[a] + xs[b - 1]) / 2, -7.2, f"{S[gi]}", ha="center", fontsize=12,
                    fontweight="bold", color="white" if c else "#777",
                    bbox=dict(boxstyle="round,pad=.35", fc=c or "white", ec=c or "#bbb"))
    ax.set_xlim(-1.5, xend)
    ax.set_ylim(-8.2, 1.2)
    ax.axis("off")
    return xs, S


def r1(ax, v, b):
    col = [GRIS] * len(v)
    for a, e in b:
        for i in range(a, e - 1):
            if v[i] == v[i + 1] and v[i] >= MIN_VAL:
                col[i] = col[i + 1] = VERDE
    base(ax, v, b, col)


def r2(ax, v, b):
    S = [None if np.isnan(v[a:e]).any() else v[a:e].sum() for a, e in b]
    sc, col, k = {}, [GRIS] * len(v), 0
    for i, s in enumerate(S):
        if s is None or s < MIN_VAL or i in sc:
            continue
        m = [j for j in range(len(S)) if j != i and S[j] is not None and eq(s, S[j])]
        if m:
            for j in [i] + m:
                sc[j] = PAL[k % len(PAL)]
            k += 1
    for gi, (a, e) in enumerate(b):
        for i in range(a, e):
            col[i] = sc.get(gi, GRIS)
    base(ax, v, b, col, sc, show_sums=True)


def r3(ax, v, b):
    r = rules(v, b)
    g = r["_corte_tras_grupo"]
    col = [GRIS] * len(v)
    for gi, (a, e) in enumerate(b):
        for i in range(a, e):
            col[i] = AZUL if gi < g else NARANJA
    xs, S = base(ax, v, b, col)
    izq, der = sum(S[:g]), sum(S[g:])
    xi = [xs[i] for i in range(b[0][0], b[g - 1][1])]
    xd = [xs[i] for i in range(b[g][0], b[-1][1])]
    ax.text(np.mean(xi), -7.4, f"{izq}", ha="center", fontsize=15, fontweight="bold", color=AZUL)
    ax.text(np.mean(xd), -7.4, f"{der}", ha="center", fontsize=15, fontweight="bold", color=NARANJA)
    xc = (xi[-1] + xd[0]) / 2
    ax.plot([xc, xc], [.8, -7.8], color=ROJO, ls="--", lw=2)
    ax.text(xc, -6.6, "≈" if eq(izq, der) or min(izq, der) / max(izq, der) > .85 else "≠",
            ha="center", fontsize=20, color=ROJO)


FILAS = [
    (r1, "1. PARES", "¿Hay cuerdas vecinas\ncon el MISMO número?"),
    (r2, "2. SUBTOTALES", "¿Hay grupos que\nSUMAN LO MISMO?"),
    (r3, "3. MITADES", "¿El quipu se parte en\nDOS MITADES iguales?"),
]


def main():
    hv, hb = huanuco()
    c = load(DATA / "medium/quipus.sqlite")
    rk = pd.read_csv(OUT / "ranking.csv")
    x = rk[(rk.q_bh <= 0.10) & (rk.n_reglas == 3)].sort_values("score", ascending=False).iloc[0]
    EJEMPLO = x.quipu_id
    g = c[(c.quipu_id == EJEMPLO) & (c.record_index == x.record_index)]
    qv, qb = g.total_value.to_numpy(float), group_bounds(g.okr_group_id.to_numpy())

    fig = plt.figure(figsize=(20, 13))
    gs = fig.add_gridspec(len(FILAS), 3, width_ratios=[1.1, 3, 3.6], hspace=.25, wspace=.04)
    fig.text(.39, .955, "HUÁNUCO (modelo depurado, G1-G4)", ha="center", fontsize=18, fontweight="bold")
    fig.text(.75, .955, f"{EJEMPLO} (candidato)", ha="center", fontsize=18, fontweight="bold")
    for row, (fn, nombre, preg) in enumerate(FILAS):
        t = fig.add_subplot(gs[row, 0]); t.axis("off")
        t.text(0, .62, nombre, fontsize=17, fontweight="bold")
        t.text(0, .35, preg, fontsize=13, va="top")
        fn(fig.add_subplot(gs[row, 1]), hv, hb)
        fn(fig.add_subplot(gs[row, 2]), qv, qb)
    fig.text(.5, .02, "Cada palito es una cuerda (más largo = número más grande). Los huecos separan grupos. "
             "Gris = no importa para esa pregunta.\nSi el candidato responde SÍ a las 3 preguntas "
             "como Huánuco → se parece. El cierre 500/500 ya no puntúa: en la costa no se espera.",
             ha="center", fontsize=13)
    fig.savefig(OUT / "reglas_explicadas.png", dpi=110)
    print("->", OUT / "reglas_explicadas.png")


if __name__ == "__main__":
    main()
