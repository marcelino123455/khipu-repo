"""Dibuja QU1001 y los candidatos de try-3 como quipus, marcando las 3 reglas que puntúan.

  - cuerda colgante: largo ~ raíz del valor, color = código Ascher (":" = jaspeado)
  - separación entre grupos = hueco; debajo de cada grupo, su suma
  - R1 pares    : arco verde entre vecinas iguales del mismo grupo
  - R2 subtotal : sumas de grupo iguales comparten el mismo color de recuadro
  - R3 mitades  : línea roja punteada donde el cuerpo se parte en dos mitades
El cierre (R4) ya no puntúa (en la costa no se espera) y no se marca.
Candidatos: los CUANTOS de mayor score con q_bh <= 0,10 en out/ranking.csv (corre antes arbol.py).

Uso (desde la raíz del repo):  python try-3/dibujar.py
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from arbol import DATA, OUT, MIN_VAL, REF_GRUPOS, RULES, eq, group_bounds, huanuco, load, rules, score

CUANTOS = 4
COL = {"W": "#efe6cf", "AB": "#c99a5b", "MB": "#8a5a2c", "KB": "#3d2616", "LB": "#d9b98a",
       "B": "#6b4423", "DB": "#4a2e17", "BL": "#2a5db0", "GG": "#7a9a3a", "G": "#3f8f3f",
       "R": "#b83a2e", "RB": "#8e3b2a", "Y": "#e0c040", "GR": "#8c8c8c", "BG": "#9a8a6a",
       "YB": "#c8a040", "LG": "#b0b0a0", "MG": "#808070", "": "#bbbbbb"}
PALETA = ["#1f77b4", "#9467bd", "#17becf", "#e377c2", "#bcbd22", "#8c564b"]


def color(code, i=0):
    parts = (code or "").replace("-", ":").split(":")
    c = parts[min(i, len(parts) - 1)]
    return COL.get(c, COL.get(c[:2], "#aaaaaa"))


def dibujar(ax, titulo, v, colores, bounds):
    r = rules(v, bounds)
    S = r["_sumas_grupo"]
    x, xs = 0.0, []
    for a, b in bounds:
        for i in range(a, b):
            xs.append(x)
            x += 1
        x += 1.2                                   # hueco entre grupos
    vmax = np.nanmax(v) if np.isfinite(np.nanmax(v)) else 1
    L = lambda val: 0.6 + 4.4 * np.sqrt(val / vmax) if np.isfinite(val) else 1.2
    ax.plot([-0.8, x - 0.6], [0, 0], color="#5a3e22", lw=4, solid_capstyle="round")

    for i, (xi, val) in enumerate(zip(xs, v)):
        c = colores[i] or ""
        y1 = -L(val)
        if ":" in c or "-" in c:                   # jaspeado: dos hebras
            ax.plot([xi - .1, xi - .1], [0, y1], color=color(c, 0), lw=4)
            ax.plot([xi + .1, xi + .1], [0, y1], color=color(c, 1), lw=4)
        else:
            ax.plot([xi, xi], [0, y1], color=color(c), lw=7, solid_capstyle="butt",
                    path_effects=None)
            ax.plot([xi, xi], [0, y1], color="#00000033", lw=0.6)
        if len(v) <= 60: ax.text(xi, y1 - .25, "?" if np.isnan(val) else f"{int(val)}", ha="center", va="top",
                fontsize=7, rotation=90 if not np.isnan(val) and val >= 1000 else 0)

    # R1 pares
    for a, b in bounds:
        for i in range(a, b - 1):
            if not np.isnan(v[i]) and v[i] == v[i + 1] and v[i] >= MIN_VAL:
                ax.annotate("", (xs[i + 1], .15), (xs[i], .15),
                            arrowprops=dict(arrowstyle="-", color="#2ca02c", lw=2,
                                            connectionstyle="arc3,rad=-.6"))
    # R2 subtotales: color compartido por sumas iguales
    ymin = -L(vmax) - 1.6
    asign, k = {}, 0
    for gi, s in enumerate(S):
        if s is None or s < MIN_VAL:
            continue
        for gj in range(gi):
            if S[gj] is not None and gj in asign and eq(S[gi], S[gj]):
                asign[gi] = asign[gj]
                break
        else:
            if any(gj != gi and S[gj] is not None and eq(s, S[gj]) for gj in range(len(S))):
                asign[gi] = PALETA[k % len(PALETA)]
                k += 1
    for gi, ((a, b), s) in enumerate(zip(bounds, S)):
        x0, x1 = xs[a] - .4, xs[b - 1] + .4
        ax.plot([x0, x0, x1, x1], [ymin + .5, ymin + .3, ymin + .3, ymin + .5], color="#555", lw=1)
        fc = asign.get(gi, "white")
        if len(bounds) <= 15 or s in (S[-1], S[-2]) or gi in asign: ax.text((x0 + x1) / 2, ymin - .1, "?" if s is None else f"{s}", ha="center", va="top",
                fontsize=8, fontweight="bold", color="white" if gi in asign else "black",
                bbox=dict(boxstyle="round,pad=.25", fc=fc, ec="#555"))
    # R3 mitades
    if "_corte_tras_grupo" in r:
        g = r["_corte_tras_grupo"]
        xc = (xs[bounds[g - 1][1] - 1] + xs[bounds[g][0]]) / 2
        ax.plot([xc, xc], [.6, ymin - 1.0], color="#d62728", ls="--", lw=1.5)
        body = S
        ax.text(xc, .75, f"{sum(body[:g])} | {sum(body[g:])}", ha="center", color="#d62728", fontsize=8)

    ref = rules(*huanuco())
    sc = score(r, ref)
    det = "  ".join(f"{k.split('_')[0]}={'—' if np.isnan(r[k]) else f'{r[k]:.2f}'}" for k in RULES)
    ax.set_title(f"{titulo}    score={'—' if np.isnan(sc) else f'{sc:.2f}'}    {det}",
                 loc="left", fontsize=10)
    ax.set_xlim(-1.2, x)
    ax.set_ylim(ymin - 1.2, 1.2)
    ax.axis("off")


def main():
    hv, hb = huanuco()
    h = load(DATA / "huanuco/quipus.sqlite")
    fichas = [(f"QU1001 Huánuco (referencia depurada, G1-G{REF_GRUPOS})", hv,
               h.color_pattern.fillna("").tolist()[:len(hv)], hb)]
    corpus = load(DATA / "medium/quipus.sqlite")
    rk = pd.read_csv(OUT / "ranking.csv")
    cand = rk[rk.q_bh <= 0.10].sort_values("score", ascending=False).head(CUANTOS)
    for q, ri in zip(cand.quipu_id, cand.record_index):
        g = corpus[(corpus.quipu_id == q) & (corpus.record_index == ri)]
        fichas.append((q, g.total_value.to_numpy(float), g.color_pattern.fillna("").tolist(),
                       group_bounds(g.okr_group_id.to_numpy())))

    fig, axes = plt.subplots(len(fichas), 1, figsize=(16, 3.6 * len(fichas)))
    for ax, f in zip(axes, fichas):
        dibujar(ax, *f)
    fig.text(.01, .005, "verde = par igual (R1) · recuadros del mismo color = grupos con igual suma (R2) · "
             "rojo = corte en mitades (R3) · ? = valor desconocido · el cierre ya no puntúa",
             fontsize=9)
    fig.tight_layout(rect=(0, .015, 1, 1))
    fig.savefig(OUT / "quipus_dibujados.png", dpi=130)
    for ax, f in zip(axes, fichas):                # también uno por uno, para la presentación
        f2, a2 = plt.subplots(figsize=(16, 3.8))
        dibujar(a2, *f)
        f2.tight_layout()
        f2.savefig(OUT / f"quipu_{f[0].split()[0]}.png", dpi=130)
        plt.close(f2)
    print("->", OUT / "quipus_dibujados.png")


if __name__ == "__main__":
    main()
