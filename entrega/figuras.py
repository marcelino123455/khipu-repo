#!/usr/bin/env python
"""Figuras para las slides (estilo consultora) y el informe académico.

Uso, desde la raíz del repo:  .venv/bin/python entrega/figuras.py [nombre ...]

Cada figura sale en entrega/figuras/<nombre>.pdf (vectorial, para LaTeX) y .png
(150 dpi, para la web). Todas las cifras se leen de las salidas versionadas de los
intentos; lo único que no existe en un CSV va en MANUAL, con su archivo y línea.
Si falta un archivo de entrada, la figura avisa y el script sigue con las demás.

Estilo: fondo blanco, tinta #111111, gris #9a9a9a y un acento terracota #AA4935
(la marca del evento) solo para lo que importa; sin títulos dentro de la figura,
etiquetas directas en vez de leyendas.
"""
from __future__ import annotations

import re
import sys
import textwrap
import traceback
import unicodedata
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "entrega" / "figuras"

INK, GRIS, ACENTO = "#111111", "#9a9a9a", "#AA4935"
GRIS_CLARO, GRIS_MUY_CLARO = "#d4d4d4", "#ececec"
ACENTO_CLARO = "#d9a79c"  # terracota atenuado: «supera al azar, pero con un nulo débil»

# Cifras que solo existen en un .md (no hay CSV que las contenga). Se intenta leerlas
# del .md con una expresión regular; si falla, se usa este valor.
MANUAL = {
    # try-10/out/formato/controles.md, línea 10: p max-T de QU1001 con S_ADJ y N3c
    "qu1001_p_s_adj_n3c": (0.0006, "try-10/out/formato/controles.md:10"),
    # docs/lecturas.md, línea 104: columnas publicadas de UR063 (Urton y Brezine 2007)
    "ur063_columnas_publicadas": ("20–18–18–20–20–15", "docs/lecturas.md:104"),
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.edgecolor": INK,
    "axes.linewidth": 0.8,
    "axes.labelcolor": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": False,
    "text.color": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
})

FIGURAS: dict = {}
GENERADAS: list = []


# ---------------------------------------------------------------- utilidades
def figura(f):
    FIGURAS[f.__name__] = f
    return f


def aviso(msg):
    print(f"  [aviso] {msg}")


def leer(ruta, **kw):
    """CSV de la raíz del repo (BOM tolerado). None y aviso si no existe."""
    p = ROOT / ruta
    if not p.exists():
        aviso(f"falta {ruta}")
        return None
    return pd.read_csv(p, encoding="utf-8-sig", **kw)


def es(x, d=2):
    """Número con coma decimal."""
    return f"{x:.{d}f}".replace(".", ",")


def miles(n):
    return f"{int(round(n)):,}".replace(",", ".")


def fp(p):
    """p con coma decimal y precisión según magnitud."""
    if p is None or (isinstance(p, float) and np.isnan(p)):
        return "p = n. d."
    if p < 1e-4 * 0.99:
        m, e = f"{p:.0e}".split("e")
        sup = str(int(e)).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
        return f"p = {m}·10{sup}"
    if p < 0.001:
        return "p = " + es(p, 4)
    if p < 0.1:
        return "p = " + es(p, 3)
    return "p = " + es(p, 2)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def col(df, *claves, excluir=()):
    """Primera columna cuyo nombre normalizado contiene alguna de las claves."""
    for c in df.columns:
        n = norm(c)
        if any(k in n for k in claves) and not any(x in n for x in excluir):
            return c
    return None


def md_valor(ruta, patron, clave):
    """Número que solo está en un .md: regex y, si falla, MANUAL (con aviso)."""
    p = ROOT / ruta
    if p.exists():
        m = re.search(patron, p.read_text(encoding="utf-8"))
        if m:
            return float(m.group(1).replace(",", "."))
    aviso(f"no pude leer {clave} de {ruta}; uso MANUAL ({MANUAL[clave][1]})")
    return MANUAL[clave][0]


def guardar(fig, nombre):
    OUT.mkdir(parents=True, exist_ok=True)
    for ext, kw in (("pdf", {}), ("png", {"dpi": 150})):
        fig.savefig(OUT / f"{nombre}.{ext}", bbox_inches="tight", pad_inches=0.06, **kw)
    plt.close(fig)
    GENERADAS.append(nombre)
    print(f"  ok  entrega/figuras/{nombre}.pdf|png")


def etiqueta_derecha(ax, y, texto, color=INK, **kw):
    ax.text(1.02, y, texto, transform=ax.get_yaxis_transform(), va="center",
            ha="left", color=color, **kw)


_AZAR_CACHE: dict = {}


def azar_consenso():
    """Línea base del consenso, igual que scripts/consenso.py (semilla 2026, 20.000
    sorteos): cuántos quipus tendrían 2 o 3+ apoyos si cada método eligiera al azar el
    mismo número de fichas. Los tamaños salen de docs/consenso_metodos.csv."""
    if _AZAR_CACHE:
        return _AZAR_CACHE
    df = leer("docs/consenso_metodos.csv")
    if df is None:
        return None
    metodos = [c for c in df.columns if re.fullmatch(r"t\d+[a-z]?", c)]
    tam = [int(df[m].notna().sum()) for m in metodos]
    rng = np.random.default_rng(2026)
    R, N = 20000, 587
    c2, c3 = np.zeros(R), np.zeros(R)
    for i in range(R):
        cnt = np.zeros(N, int)
        for k in tam:
            cnt[rng.choice(N, k, replace=False)] += 1
        c2[i], c3[i] = (cnt >= 2).sum(), (cnt >= 3).sum()
    o2, o3 = int((df.apoyos >= 2).sum()), int((df.apoyos >= 3).sum())
    _AZAR_CACHE.update(o2=o2, o3=o3, m2=c2.mean(), m3=c3.mean(),
                       p2=(c2 >= o2).mean(), p3=(c3 >= o3).mean(), R=R)
    return _AZAR_CACHE


def puntos_obs_esp(ax, filas, escala_log=True, xlim=None):
    """filas: lista de dicts {etiqueta, obs, esp, color, nota, grupo(opcional)}.
    Puntos observado (lleno) frente a esperado por azar (anillo), de arriba abajo."""
    n = len(filas)
    ys = np.arange(n)[::-1].astype(float)
    for y, f in zip(ys, filas):
        c = f.get("color", INK)
        o, e = f["obs"], f["esp"]
        ax.plot([e, o], [y, y], color=c, lw=1.6, alpha=0.55, zorder=1, solid_capstyle="butt")
        ax.scatter([e], [y], s=44, facecolor="white", edgecolor=GRIS, lw=1.3, zorder=3)
        ax.scatter([o], [y], s=52, color=c, zorder=4)
        arriba = o >= e
        ax.annotate(f.get("txt_obs", miles(o) if o >= 10 else es(o, 0 if float(o).is_integer() else 1)),
                    (o, y), xytext=(0, 8 if arriba else -8), textcoords="offset points",
                    ha="center", va="bottom" if arriba else "top", fontsize=8.5, color=c,
                    fontweight="bold")
        ax.annotate(f.get("txt_esp", es(e, 2 if e < 10 else 1)), (e, y),
                    xytext=(0, -8 if arriba else 8), textcoords="offset points",
                    ha="center", va="top" if arriba else "bottom", fontsize=8, color=GRIS)
    ax.set_yticks(ys)
    ax.set_yticklabels([f["etiqueta"] for f in filas], fontsize=9)
    ax.set_ylim(-0.7, n - 0.3)
    if escala_log:
        ax.set_xscale("log")
    if xlim:
        ax.set_xlim(*xlim)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    for y, f in zip(ys, filas):
        if f.get("nota"):
            etiqueta_derecha(ax, y, f["nota"], color=f.get("color_nota", f.get("color", INK)), fontsize=8.5)
    return ys


# ---------------------------------------------------------------- 1. modelo
COLOR_ASCHER = {"W": "#ffffff", "KB": "#4b2e1e", "AB": "#b98a5c", "BL": "#a9c6e2", "GG": "#8c9b87"}


def _cordon(ax, x, y_ini, y_fin, patron, fuera, ancho=0.5):
    """Colgante vertical con borde; el jaspeado A:B se dibuja en franjas."""
    colores = [COLOR_ASCHER.get(p, "#cccccc") for p in str(patron).split(":")]
    alfa = 0.38 if fuera else 1.0
    borde = GRIS if fuera else INK
    alto = y_ini - y_fin
    if len(colores) == 1:
        ax.add_patch(Rectangle((x - ancho / 2, y_fin), ancho, alto, facecolor=colores[0],
                               edgecolor=borde, lw=0.7, alpha=alfa, zorder=3))
        return
    n = 8
    h = alto / n
    for i in range(n):
        ax.add_patch(Rectangle((x - ancho / 2, y_ini - (i + 1) * h), ancho, h,
                               facecolor=colores[i % len(colores)], edgecolor="none",
                               alpha=alfa, zorder=3))
    ax.add_patch(Rectangle((x - ancho / 2, y_fin), ancho, alto, facecolor="none",
                           edgecolor=borde, lw=0.7, alpha=1.0 if not fuera else 0.6, zorder=4))


def _llave(ax, x0, x1, y, color, lw=1.5, alto=0.07):
    ax.plot([x0, x0, x1, x1], [y - alto, y, y, y - alto], color=color, lw=lw,
            solid_capstyle="butt", zorder=2)


@figura
def modelo_qu1001():
    c = leer("data/huanuco/cords.csv")
    g = leer("data/huanuco/model_group_spacing.csv")
    if c is None or g is None:
        return
    n1 = c[c.okr_level == 1].sort_values("recorded_order")
    sub = c[c.okr_level > 1]
    grupo_de = {o: int(r.model_group) for _, r in g.iterrows()
                for o in range(int(r.first_order), int(r.last_order) + 1)}
    esp = {int(r.model_group): (0.0 if pd.isna(r.group_spacing_cm) else float(r.group_spacing_cm))
           for _, r in g.iterrows()}
    PASO = 1.3  # separación entre cuerdas del mismo grupo (unidades de dibujo)
    K = 0.45  # unidades de dibujo por cm de espaciado (los cm de la ficha son ilustrativos)
    x, cur, prev = {}, 0.0, None
    for _, r in n1.iterrows():
        o, gi = int(r.recorded_order), grupo_de[int(r.recorded_order)]
        if prev is not None:
            cur += PASO if gi == prev else PASO + K * esp[prev]
        x[o], prev = cur, gi
    suma = {int(m): float(n1[n1.recorded_order.map(grupo_de) == m].total_value.sum()) for m in g.model_group}
    dentro = {1, 2, 3, 4}
    xmax = max(x.values())

    fig, ax = plt.subplots(figsize=(10.2, 3.7))
    ax.set_xlim(-1.2, xmax + 1.2)
    ax.set_ylim(-1.95, 1.25)
    ax.axis("off")
    ax.plot([-0.8, xmax + 0.8], [0, 0], color=INK, lw=3.2, solid_capstyle="round", zorder=5)
    L = 1.0
    for _, r in n1.iterrows():
        o = int(r.recorded_order)
        fuera = grupo_de[o] not in dentro
        _cordon(ax, x[o], -0.02, -L, r.color_pattern, fuera)
        ax.text(x[o], 0.13, miles(r.total_value), ha="center", va="bottom", fontsize=7.4,
                color=GRIS if fuera else INK, fontweight="normal" if fuera else "bold")
    # subsidiarias (nivel 2): cuelgan de su cuerda madre
    xsub = []
    for _, r in sub.iterrows():
        pid = r.parent_cord_id
        padre = n1[n1.cord_id == pid]
        if padre.empty:
            continue
        xp = x[int(padre.recorded_order.iloc[0])]
        xs = xp + PASO / 2
        ax.plot([xp + 0.2, xs], [-0.45, -0.45], color=GRIS, lw=0.8, zorder=2)
        _cordon(ax, xs, -0.45, -0.8, r.color_pattern, True, ancho=0.2)
        ax.text(xs, -0.84, miles(r.total_value), ha="center", va="top", fontsize=6.5, color=GRIS)
        xsub.append(xs)
    # grupos
    for m in g.model_group:
        m = int(m)
        xs = [x[o] for o in grupo_de if grupo_de[o] == m]
        x0, x1 = min(xs) - 0.38, max(xs) + 0.38
        col_g = INK if m in dentro else GRIS
        ax.plot([x0, x1], [-1.1, -1.1], color=col_g if m in dentro else GRIS_CLARO, lw=1.0)
        ax.text((x0 + x1) / 2, -1.16, f"G{m}", ha="center", va="top", fontsize=9, color=col_g,
                fontweight="bold" if m in dentro else "normal")
        if m in dentro:
            ax.text((x0 + x1) / 2, -1.42, miles(suma[m]), ha="center", va="top", fontsize=8, color=GRIS)
    # llaves
    def rango(ms):
        xs = [x[o] for o in grupo_de if grupo_de[o] in ms]
        return min(xs) - 0.38, max(xs) + 0.38
    y_ll = 0.62
    a0, a1 = rango({1, 2})
    _llave(ax, a0, a1, y_ll, ACENTO)
    ax.text((a0 + a1) / 2, y_ll + 0.09, f"estatal · {miles(suma[1] + suma[2])}", ha="center", va="bottom",
            fontsize=10, color=ACENTO, fontweight="bold")
    l0, l1 = rango({3, 4})
    _llave(ax, l0, l1, y_ll, ACENTO)
    ax.text((l0 + l1) / 2, y_ll + 0.09, f"local · 6 categorías · {miles(suma[3] + suma[4])}", ha="center",
            va="bottom", fontsize=10, color=ACENTO, fontweight="bold")
    f0, f1 = rango({5, 6, 7})
    _llave(ax, f0, f1, y_ll, GRIS_CLARO)
    ax.text((f0 + f1) / 2, y_ll + 0.09, "G5–G7: fuera del\nmodelo básico", ha="center", va="bottom",
            fontsize=8.5, color=GRIS)
    if xsub:
        xm = float(np.mean(xsub))
        ax.plot([xm, xm], [-1.0, -1.72], color=GRIS_CLARO, lw=0.8)
        ax.text(xm - 0.3, -1.78, "subsidiarias: fuera del modelo básico", ha="left", va="top",
                fontsize=8.5, color=GRIS)
    guardar(fig, "modelo_qu1001")


# ---------------------------------------------------------------- 2. real vs azar
@figura
def real_vs_azar():
    filas = []  # (bloque, etiqueta, obs, esp, p, estado, nota_extra)

    def add(bloque, etiqueta, obs, esp, p, estado, extra="", ptxt=None):
        filas.append(dict(bloque=bloque, etiqueta=etiqueta, obs=float(obs), esp=float(esp),
                          p=p, estado=estado, extra=extra, ptxt=ptxt))

    lg = leer("try-10/out/posicion/locke_global.csv")
    if lg is not None:
        r = lg[lg.region == "total"].iloc[0]
        add("Contabilidad", "Regla de Locke\n(cuerda superior = suma)", r.exactas_total_real, r.media_nulo, r.p_global, "supera")
    si = leer("try-10/out/posicion/sumas_internas_global.csv")
    if si is not None:
        r = si[si.region == "total"].iloc[0]
        add("Contabilidad", "Sumas internas\n(bloque = suma de bloques)", r.hits_real, r.media_nulo, r.p_global, "supera")
    try:
        import json
        rj = json.loads((ROOT / "try-9/out/bloques/resumen.json").read_text(encoding="utf-8"))
        nombres = {"R-SUMA": "Bloques paralelos: sumas\nentre fichas", "R-DUP": "Bloques paralelos:\nduplicados",
                   "R-PROP": "Bloques paralelos:\nrepartos proporcionales"}
        for t in rj["globales"]:
            add("Contabilidad", nombres.get(t["tipo"], t["tipo"]), t["real"], t["media_nulo"], t["p"], "supera")
    except Exception as e:  # noqa: BLE001
        aviso(f"falta try-9/out/bloques/resumen.json ({e})")
    az = azar_consenso()
    if az:
        add("Contabilidad", "Consenso entre métodos\n(≥ 3 apoyos)", az["o3"], az["m3"], az["p3"], "supera",
                ptxt="p < 0,0001" if az["p3"] < 1e-4 else None)

    gl = leer("try-10/out/formato/global.csv")
    if gl is not None:
        t = gl[gl.region == "total"].set_index("combo")
        if "S_ADJ_N3c" in t.index:
            r = t.loc["S_ADJ_N3c"]
            add("Formato de Huánuco", "Composición en bloques de 6\nunidades, frente al redondeo", r.p_le_005, r.esperados,
                r.p_binomial, "no", f"{int(r.evaluables)} fichas")
        if "S_ADJ_N1g" in t.index:
            r = t.loc["S_ADJ_N1g"]
            add("Formato de Huánuco", "Composición, frente a barajar\ndentro del grupo", r.p_le_005, r.esperados,
                r.p_binomial, "debil", "nulo débil")
    fn = leer("try-10/out/formato/formato_nulo.csv")
    if fn is not None:
        t = fn[(fn.region == "total") & (fn.metrica == "bloques")].set_index("tipo")
        r = t.loc["F-ESP"]
        add("Formato de Huánuco", "Formato F-ESP: 6 unidades\npor espaciado", r.real, r.media_nula, r.p_inferior, "no")
        r = fn[(fn.region == "total") & (fn.metrica == "bloques") & (fn.nulo == "N-tramo-g")].iloc[0]
        add("Formato de Huánuco", "Formato F-COL: 6 tramos de\n2 colores", r.real, r.media_nula, r.p_superior, "debil",
            "nulo sesgado")
    pr = leer("try-10/out/posicion/proporcional_global.csv")
    if pr is not None:
        r = pr[pr.region == "total"].iloc[0]
        add("Formato de Huánuco", "Formato 1:2 en número\nde cuerdas", r.S_12_real, r.media_nulo, r.p_global, "no")
    if not filas:
        return

    colores = {"supera": ACENTO, "no": GRIS, "debil": ACENTO_CLARO}
    items, y_bloques = [], {}
    for b in ["Contabilidad", "Formato de Huánuco"]:
        sel = [f for f in filas if f["bloque"] == b]
        if not sel:
            continue
        items.append(("hdr", b))
        items += [("fila", f) for f in sel]
    # posiciones: cabeceras ocupan una fila
    n = len(items)
    fig, ax = plt.subplots(figsize=(7.4, 0.46 * n + 0.9))
    ys = np.arange(n)[::-1].astype(float)
    ticks, labels = [], []
    for y, (tipo, v) in zip(ys, items):
        if tipo == "hdr":
            ax.text(-0.02, y, v.upper(), transform=ax.get_yaxis_transform(), ha="right", va="center",
                    fontsize=8.5, color=INK, fontweight="bold")
            ax.axhline(y - 0.0, xmin=0, xmax=1, color=GRIS_MUY_CLARO, lw=0.8, zorder=0)
            continue
        f = v
        c = colores[f["estado"]]
        o, e = max(f["obs"], 1e-3), max(f["esp"], 1e-3)
        ax.plot([e, o], [y, y], color=c, lw=1.8, alpha=0.6, zorder=1, solid_capstyle="butt")
        ax.scatter([e], [y], s=44, facecolor="white", edgecolor=GRIS, lw=1.3, zorder=3)
        ax.scatter([o], [y], s=54, color=c, zorder=4)
        derecha = o >= e  # el observado va al lado de fuera del par
        ax.annotate(miles(o) if o >= 10 else es(o, 0 if float(o).is_integer() else 1), (o, y),
                    xytext=(8 if derecha else -8, 0), textcoords="offset points", ha="left" if derecha else "right",
                    va="center", fontsize=8.8, color=c if f["estado"] != "debil" else "#8a4a3d", fontweight="bold")
        ax.annotate(es(e, 2 if e < 10 else 1), (e, y), xytext=(-8 if derecha else 8, 0), textcoords="offset points",
                    ha="right" if derecha else "left", va="center", fontsize=8, color=GRIS)
        nota = f.get("ptxt") or fp(f["p"])
        if f["estado"] == "no" and f["obs"] < f["esp"]:
            nota = "menos que el azar"
        nota_txt = nota + (f"\n{f['extra']}" if f["extra"] and f["estado"] != "supera" and f["obs"] >= f["esp"] else "")
        etiqueta_derecha(ax, y, nota_txt, color=c if f["estado"] == "supera" else (GRIS if f["estado"] == "no" else "#8a4a3d"),
                         fontsize=8.5)
        ticks.append(y)
        labels.append(f["etiqueta"])
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels, fontsize=8.8)
    ax.tick_params(axis="y", length=0, pad=6)
    ax.spines["left"].set_visible(False)
    ax.set_xscale("log")
    ax.set_xlim(0.004, 4000)
    ax.set_ylim(-0.8, n - 0.2)
    ax.set_xlabel("conteo en el corpus (escala logarítmica)", fontsize=9, color=GRIS)
    ax.tick_params(axis="x", labelsize=8.5, colors=GRIS)
    ax.spines["bottom"].set_color(GRIS)
    # leyenda directa, arriba (símbolos y palabras en su color)
    ax.annotate("●  observado", (0.0, 1.0), xycoords="axes fraction", xytext=(0, 12), textcoords="offset points",
                color=ACENTO, fontsize=8.8, va="bottom", ha="left")
    ax.annotate("○  esperado por azar", (0.0, 1.0), xycoords="axes fraction", xytext=(88, 12), textcoords="offset points",
                color=GRIS, fontsize=8.8, va="bottom", ha="left")
    ax.annotate("● claro: supera, con nulo débil", (0.0, 1.0), xycoords="axes fraction", xytext=(215, 12),
                textcoords="offset points", color="#8a4a3d", fontsize=8.8, va="bottom", ha="left")
    fig.subplots_adjust(left=0.34, right=0.78)
    guardar(fig, "real_vs_azar")


# ---------------------------------------------------------------- 3. controles
@figura
def controles():
    filas = []  # (título, subtítulo, cifra)
    # --- Puruchuco (try-9)
    hs = leer("try-9/out/bloques/hits_suma.csv")
    hd = leer("try-9/out/bloques/hits_dup.csv")
    if hs is not None:
        s = hs[(hs.quipu_id == "QU0292") & (hs.quipu_id_objetivo == "QU0291") & (hs.k == 3)]
        if not s.empty:
            r = s.sort_values("p_hit").iloc[0]
            filas.append(("Puruchuco: UR068 A + B + C = UR067 (= UR066)",
                          f"Urton y Brezine (2007) · try-9 · {int(r.iguales)} iguales, "
                          f"{int(r.cercanas)} cercanas, {int(r.distintas)} distintas",
                          fp(float(r.p_hit))))
    if hd is not None:
        d = hd[(hd.quipu_id == "QU0290") & (hd.quipu_id_objetivo == "QU0291")]
        if not d.empty:
            r = d.sort_values("p_hit").iloc[0]
            filas.append(("Puruchuco: UR066 ↔ UR067, duplicado",
                          f"mismos valores, color sustituido · try-9 · {int(r.iguales)} de {int(r.iguales + r.cercanas + r.distintas)} iguales",
                          fp(float(r.p_hit))))
    # --- QU0131, QU0067, QU0001 (try-10, posición)
    si = leer("try-10/out/posicion/sumas_internas.csv")
    if si is not None and (si.quipu_id == "QU0131").any():
        r = si[si.quipu_id == "QU0131"].sort_values("puesto").iloc[0]
        filas.append(("QU0131: G2 + G3 + G4 = G1 (suma interna)",
                      f"publicada en Urton (2025), fig. 34 · try-10 · {int(r.iguales)} iguales y {int(r.cercanas)} por 1 de {int(r.n_eval)}",
                      fp(float(r.p_ficha))))
    pr = leer("try-10/out/posicion/proporcional.csv")
    if pr is not None and (pr.quipu_id == "QU0067").any():
        r = pr[pr.quipu_id == "QU0067"].iloc[0]
        filas.append(("QU0067: formato 1:2 en número de cuerdas",
                      f"Urton (2025), cap. IV · try-10 · {int(r.S_12)} pares frente a {es(r.media_nulo, 1)} esperados",
                      "q = " + es(float(r.q), 3)))
    lo = leer("try-10/out/posicion/locke.csv")
    if lo is not None and (lo.quipu_id == "QU0001").any():
        r = lo[lo.quipu_id == "QU0001"].iloc[0]
        filas.append(("QU0001: regla de Locke",
                      f"cuerda superior n.º {int(r.t_recorded_order)} = {int(r.t_valor)} = suma de las cuerdas {r.ant_rango} · guía oficial · try-10",
                      fp(float(r.p_ficha))))
    # --- QU0287 (formato)
    bf = leer("try-10/out/formato/bloques_formato.csv")
    if bf is not None:
        pub = MANUAL["ur063_columnas_publicadas"][0]
        b = bf[(bf.quipu_id == "QU0287") & (bf.tipo == "F-ESP")]
        ok = (b["tamaños"] == pub).any()
        if not ok:
            aviso("QU0287: F-ESP no devuelve los tamaños publicados")
        filas.append(("QU0287: las 6 columnas de UR063",
                      f"tamaños {pub.replace('–', '·')} publicados (Urton y Brezine 2007) · try-10, F-ESP",
                      "6 de 6" if ok else "no recuperado"))
        q = bf[(bf.quipu_id == "QU1001") & (bf.tipo == "F-COL")]
        if not q.empty:
            r = q.iloc[0]
            pq = md_valor("try-10/out/formato/controles.md", r"\| S_ADJ_N3c \| ([0-9,]+) \|", "qu1001_p_s_adj_n3c")
            filas.append(("QU1001: bloque local (cuerdas 7–21)",
                          f"Rojas · try-10 · 6 tramos {str(r['tamaños']).replace('–', '·')} · S_ADJ = {int(r.S_ADJ)} de {int(r.n_pares_evaluables)} pares",
                          fp(pq)))
    po = leer("try-10/out/formato/potencia.csv")
    if po is not None:
        a = po[(po.escala == "1") & (po.ruido == 0) & (po.tipo == "real") & (po.combo == "S_ADJ_N3c")].iloc[0]
        s0 = po[(po.tipo == "sin inserción") & (po.combo == "S_ADJ_N3c")].iloc[0]
        filas.append(("Huánuco sintético en 100 fichas reales: potencia",
                      f"escala 1 · formato en {int(round(100 * a.tasa_formato))} % · "
                      f"composición frente a {int(round(100 * s0.tasa_p_le_005))} % sin inserción · try-10",
                      f"{int(round(100 * a.tasa_p_le_005))} %"))
    if not filas:
        return
    n = len(filas)
    fig, ax = plt.subplots(figsize=(7.4, 0.72 * n + 0.3))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, n)
    ax.axis("off")
    for i, (t, sub, cifra) in enumerate(filas):
        y = n - i - 0.5
        ax.plot([0, 1], [n - i, n - i], color=GRIS_MUY_CLARO, lw=0.9)
        ax.text(0.0, y, "✓", color=ACENTO, fontsize=17, fontweight="bold", va="center", ha="left")
        ax.text(0.045, y + 0.17, t, color=INK, fontsize=10.2, fontweight="bold", va="center")
        ax.text(0.045, y - 0.18, "\n".join(textwrap.wrap(sub, 84)), color=GRIS, fontsize=7.6, va="center", linespacing=1.15)
        ax.text(1.0, y, cifra, color=ACENTO, fontsize=12, fontweight="bold", va="center", ha="right")
    ax.plot([0, 1], [0, 0], color=GRIS_MUY_CLARO, lw=0.9)
    guardar(fig, "controles")


# ---------------------------------------------------------------- 4. potencia
@figura
def potencia():
    po = leer("try-10/out/formato/potencia.csv")
    if po is None:
        return
    po = po.copy()
    po["escala"] = po["escala"].astype(str)
    orden = ["1/20", "1/10", "1", "5"]
    nombres = ["×1/20", "×1/10", "×1", "×5"]
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.5), sharey=True)
    for ax, ruido, ttl in zip(axs, [0.0, 0.2], ["sin ruido", "con ruido (20 % de cuerdas ±10 %, 10 % NULL)"]):
        def serie(tipo, campo, combo):
            v = []
            for e in orden:
                s = po[(po.escala == e) & (po.ruido == ruido) & (po.tipo == tipo) & (po.combo == combo)]
                v.append(100 * float(s[campo].iloc[0]) if not s.empty else np.nan)
            return v
        xs = np.arange(len(orden))
        form = serie("real", "tasa_formato", "S_ADJ_N3c")
        comp = serie("real", "tasa_p_le_005", "S_ADJ_N3c")
        senu = serie("señuelo", "tasa_p_le_005", "S_ADJ_N3c")
        s0 = po[(po.tipo == "sin inserción") & (po.combo == "S_ADJ_N3c")].iloc[0]
        f0 = 100 * float(s0.tasa_formato)
        c0 = 100 * float(s0.tasa_p_le_005)
        for y0, c in ((f0, INK), (c0, GRIS)):
            ax.axhline(y0, color=c, lw=0.9, ls=(0, (2, 2)), alpha=0.7, zorder=1)
        ax.plot(xs, form, color=INK, lw=1.8, marker="o", ms=5, zorder=3)
        ax.plot(xs, senu, color=GRIS, lw=1.8, marker="o", ms=5, zorder=3)
        ax.plot(xs, comp, color=ACENTO, lw=2.4, marker="o", ms=6, zorder=4)
        ax.set_xticks(xs)
        ax.set_xticklabels(nombres, fontsize=9)
        ax.set_xlim(-0.35, len(orden) - 0.35 + 0.0)
        ax.set_ylim(-3, 107)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.set_yticklabels(["0", "25", "50", "75", "100 %"], fontsize=9)
        ax.text(0.0, 1.03, ttl, transform=ax.transAxes, fontsize=8.5, color=GRIS, va="bottom")
        ax.spines["left"].set_color(GRIS)
        ax.spines["bottom"].set_color(GRIS)
        ax.set_xlabel("escala del bloque insertado", fontsize=8.5, color=GRIS)
    # leyenda directa: palabras en su color, sobre los paneles
    fig.text(0.07, 1.0, "formato detectado", color=INK, fontsize=9, ha="left", va="bottom", fontweight="bold")
    fig.text(0.30, 1.0, "composición (frente al redondeo)", color=ACENTO, fontsize=9, ha="left", va="bottom", fontweight="bold")
    fig.text(0.66, 1.0, "señuelo barajado", color=GRIS, fontsize=9, ha="left", va="bottom", fontweight="bold")
    b_ = axs[1]
    b_.text(3.72, f0, f"sin inserción:\nformato {int(round(f0))} %", color=INK, fontsize=7.8, va="bottom", alpha=0.85, clip_on=False)
    b_.text(3.72, c0, f"composición {int(round(c0))} %", color=GRIS, fontsize=7.8, va="top", clip_on=False)
    axs[0].text(1.5, 24, "N3c pierde potencia\nen ×1/20 y ×5", fontsize=7.8,
                color=ACENTO, va="center", ha="center")
    axs[0].set_ylabel("detección en 100 fichas reales", fontsize=8.5, color=GRIS)
    fig.subplots_adjust(wspace=0.35, right=0.84, top=0.88)
    guardar(fig, "potencia")


# ---------------------------------------------------------------- 5. embudo
@figura
def embudo():
    df = leer("try-4-m/out/embudo.csv")
    if df is None:
        return
    paneles = [("A", "A · el formato primero"), ("B", "B · el tipo de cuenta primero")]
    fig, axs = plt.subplots(2, 1, figsize=(7.0, 5.3))
    for ax, (forma, rotulo) in zip(axs, paneles):
        d = df[df.forma == forma].reset_index(drop=True)
        if d.empty:
            continue
        pasos = [("Fichas del corpus", int(d.entran.iloc[0]), 0, True)]
        for _, r in d.iterrows():
            lab = re.sub(r"^[AB]\d[ab]? ", "", r.paso)
            pasos.append((f"{r.paso.split(' ')[0]} · {lab}", int(r.pasan), int(r.no_evaluables), bool(r.QU1001_pasa_este_paso)))
        n = len(pasos)
        ys = np.arange(n)[::-1]
        for y, (lab, v, ne, q) in zip(ys, pasos):
            primero = lab == "Fichas del corpus"
            ax.barh(y, v, height=0.62, color=GRIS_CLARO if primero else INK, zorder=2)
            txt = miles(v)
            ax.text(v + 12, y, txt, va="center", ha="left", fontsize=10.5, fontweight="bold",
                    color=ACENTO if v == 0 else INK)
            if ne > 0:
                ax.text(v + 12 + 52 + 20 * (len(txt) - 1), y, f"{miles(ne)} no evaluables", va="center", ha="left",
                        fontsize=8, color=GRIS)
        ax.set_yticks(ys)
        ax.set_yticklabels(["\n".join(textwrap.wrap(p[0], 34)) for p in pasos], fontsize=8.5)
        ax.set_xlim(0, 760)
        ax.tick_params(axis="y", length=0)
        ax.set_xticks([])
        for s in ("bottom", "top", "right"):
            ax.spines[s].set_visible(False)
        ax.spines["left"].set_color(GRIS)
        ax.text(-0.01, 1.04, rotulo, transform=ax.transAxes, fontsize=9.5, fontweight="bold", color=INK,
                ha="right", va="bottom")
    # QU1001 pasa todos los pasos (columna QU1001_pasa_este_paso)
    todos = df[df.forma.isin(["A", "B"])].QU1001_pasa_este_paso.astype(bool).all()
    if todos:
        fig.text(0.99, 0.005, "QU1001 pasa todos los pasos", ha="right", va="bottom", fontsize=8.5, color=ACENTO)
    fig.subplots_adjust(left=0.46, right=0.98, hspace=0.45)
    guardar(fig, "embudo")


# ---------------------------------------------------------------- 6. consenso
NOMBRES_T = {"t1": "try-1 · motivo", "t2": "try-2 · rasgos", "t3": "try-3 · sumas", "t4": "try-4 · TDA",
             "t5": "try-5 · color", "t6": "try-6 · 2 + 4", "t7": "try-7 · contabilidad", "t8": "try-8 · BLAST",
             "t9b": "try-9 · bloques", "t9u": "try-9 · unidad 1 %", "t10f": "try-10 · formato",
             "t10p": "try-10 · posición"}


@figura
def consenso():
    df = leer("docs/consenso_metodos.csv")
    if df is None:
        return
    metodos = [c for c in df.columns if re.fullmatch(r"t\d+[a-z]?", c)]
    d = df[df.apoyos >= 2].sort_values(["apoyos", "quipu_id"], ascending=[False, True]).reset_index(drop=True)
    n, m = len(d), len(metodos)
    fig, ax = plt.subplots(figsize=(6.9, 0.235 * n + 1.9))
    ys = np.arange(n)[::-1]
    for i, r in d.iterrows():
        y = ys[i]
        c = ACENTO if r.apoyos >= 3 else INK
        ax.plot([-0.6, m + 0.7], [y, y], color=GRIS_MUY_CLARO, lw=0.7, zorder=0)
        for j, t in enumerate(metodos):
            if pd.notna(r[t]) and str(r[t]).strip() != "":
                ax.scatter([j], [y], marker="s", s=68, color=c, zorder=3, linewidths=0)
        ax.text(m + 0.35, y, str(int(r.apoyos)), ha="center", va="center", fontsize=9.5, fontweight="bold", color=c)
    ax.set_yticks(ys)
    ax.set_yticklabels(d.quipu_id, fontsize=8.6)
    for lab, a in zip(ax.get_yticklabels(), d.apoyos):
        lab.set_color(ACENTO if a >= 3 else INK)
        if a >= 3:
            lab.set_fontweight("bold")
    ax.xaxis.tick_top()
    ax.set_xticks(range(m))
    ax.set_xticklabels([NOMBRES_T.get(t, t) for t in metodos], rotation=55, ha="left", fontsize=8.2)
    ax.text(m + 0.35, n - 0.1 + 0.55, "apoyos", ha="center", va="bottom", fontsize=8.2, color=GRIS)
    ax.tick_params(length=0)
    for s in ("left", "bottom", "right", "top"):
        ax.spines[s].set_visible(False)
    ax.set_xlim(-0.6, m + 0.8)
    ax.set_ylim(-0.7, n - 0.3)
    # separación 3+ / 2 y cifras de azar
    n3 = int((d.apoyos >= 3).sum())
    ax.plot([-0.6, m + 0.7], [ys[n3 - 1] - 0.5] * 2, color=ACENTO, lw=0.9, zorder=1)
    az = azar_consenso()
    if az:
        ax.text(m + 1.15, np.mean(ys[:n3]), f"{n3} quipus con 3 apoyos\nazar: {es(az['m3'], 2)}", fontsize=8.5,
                color=ACENTO, va="center", fontweight="bold", clip_on=False)
        ax.text(m + 1.15, np.mean(ys[n3:]), f"{az['o2']} con 2 o más\nazar: {es(az['m2'], 1)}", fontsize=8.5,
                color=GRIS, va="center", clip_on=False)
    guardar(fig, "consenso")


# ---------------------------------------------------------------- 7. condicionales
def _leer_primero(*rutas):
    for r in rutas:
        if (ROOT / r).exists():
            return r, leer(r)
    aviso("faltan: " + ", ".join(rutas) + " (se generan en try-11 / try-5-m)")
    return None, None


def _es_texto(serie):
    return not pd.api.types.is_numeric_dtype(serie) and not pd.api.types.is_bool_dtype(serie)


def _cols_texto(df, excluir=()):
    return [c for c in df.columns if _es_texto(df[c]) and c not in excluir]


REGLAS = {"R0": "R0 · sin nudos = NULL", "R1": "R1 · sin nudos = 0", "R2": "R2 · 0 si la terminación lo verifica",
          "R3": "R3 · R2 sin cuerdas rotas"}


def _filtrar_agregado(df):
    """Si el CSV mezcla filas por ficha y filas agregadas (sin quipu_id), usa solo las agregadas."""
    c_q = col(df, "quipu_id")
    if c_q is not None and df[c_q].isna().any() and df[c_q].notna().any():
        return df[df[c_q].isna()]
    return df


@figura
def cero_puruchuco():
    ruta, df = _leer_primero("try-11/out/cero_resumen.csv", "try-11/out/cero_puruchuco.csv")
    if df is None:
        return
    c_regla = col(df, "regla", "rule")
    if c_regla is None:
        aviso(f"{ruta}: no encuentro la columna de regla. Columnas: {list(df.columns)}")
        return
    c_niv = col(df, "nivel")
    if c_niv is not None and (df[c_niv].astype(str).str.contains("Puruchuco")).any():
        df = df[df[c_niv].astype(str).str.contains("Puruchuco")]
    grupos = {"aciertos": ("igual", "acierto", "cercana"), "errores": ("distint", "error", "fallo"),
              "no evaluables": ("no_eval", "noeval", "no_evalu")}
    cols = {k: [c for c in df.columns if any(t in norm(c) for t in v) and pd.api.types.is_numeric_dtype(df[c])]
            for k, v in grupos.items()}
    if any(cols.values()):  # formato ancho: una columna por clase
        df = _filtrar_agregado(df[df[[c for v in cols.values() for c in v]].notna().any(axis=1)])
        tab = pd.DataFrame({k: (df.groupby(c_regla)[v].sum().sum(axis=1) if v else 0) for k, v in cols.items()})
    else:  # formato largo: una fila por posición con una columna de resultado
        c_res = next((c for c in df.columns if c != c_regla and _es_texto(df[c]) and
                      df[c].astype(str).map(norm).isin(["igual", "cercana", "distinta", "no_evaluable"]).any()), None)
        if c_res is None:
            aviso(f"{ruta}: no reconozco las clases de resultado. Columnas: {list(df.columns)}")
            return
        r = df[c_res].astype(str).map(norm)
        clase = r.map({"igual": "aciertos", "cercana": "aciertos", "distinta": "errores", "no_evaluable": "no evaluables"})
        tab = pd.crosstab(df[c_regla], clase)
    tab = tab.reindex(columns=["aciertos", "errores", "no evaluables"], fill_value=0).sort_index()
    tab = tab[tab.sum(axis=1) > 0]
    fig, ax = plt.subplots(figsize=(6.5, 0.8 * len(tab) + 1.2))
    ys = np.arange(len(tab))[::-1]
    cmap = {"aciertos": INK, "errores": ACENTO, "no evaluables": GRIS_CLARO}
    vistas = set()
    for y, (regla, fila) in zip(ys, tab.iterrows()):
        x0 = 0
        for k in tab.columns:
            v = float(fila[k])
            if v <= 0:
                continue
            ax.barh(y, v, left=x0, height=0.58, color=cmap[k], zorder=2)
            ax.text(x0 + v / 2, y, f"{int(v)}", ha="center", va="center", fontsize=9.5, fontweight="bold",
                    color="white" if k != "no evaluables" else INK)
            if k not in vistas:
                vistas.add(k)
                ax.text(x0 + v / 2, y + 0.42, k, ha="center", va="bottom", fontsize=8.5,
                        color=cmap[k] if k != "no evaluables" else GRIS, fontweight="bold" if k == "errores" else "normal")
            x0 += v
    ax.set_yticks(ys)
    ax.set_yticklabels(["\n".join(textwrap.wrap(REGLAS.get(r, str(r)), 20)) for r in tab.index], fontsize=9)
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0)
    for s_ in ("bottom", "top", "right"):
        ax.spines[s_].set_visible(False)
    ax.set_ylim(-0.6, len(tab) - 0.1 + 0.45)
    ax.set_xlabel("posiciones de UR068 A + B + C frente a UR066 y UR067", fontsize=8.5, color=GRIS)
    guardar(fig, "cero_puruchuco")


def _dots_generico(nombre, ruta, df, filtro=None, figsize=(7.0, 3.6), renombrar=None, xlim=None):
    """Observado frente a esperado por azar, detectando las columnas por nombre aproximado."""
    c_obs = col(df, "observ")
    c_esp = col(df, "esperad", "expected")
    if c_obs is None or c_esp is None:
        aviso(f"{ruta}: no encuentro observados/esperados. Columnas: {list(df.columns)}")
        return
    if filtro is not None:
        df = filtro(df)
    if df.empty:
        aviso(f"{ruta}: sin filas tras el filtro")
        return
    c_nota = next((c for c in df.columns if norm(c) in ("p_global", "p")), None)
    txt_cols = [c for c in _cols_texto(df, excluir=(c_obs, c_esp)) if df[c].nunique() > 1][:3]
    filas = []
    for _, r in df.iterrows():
        partes = [str(r[c]) for c in txt_cols]
        inv = any("invert" in norm(x) for x in partes)
        if renombrar:
            partes = [renombrar.get(x, x) for x in partes]
        etq = " · ".join(partes) or str(r.name)
        o, e = float(r[c_obs]), float(r[c_esp])
        pv = float(r[c_nota]) if c_nota and pd.notna(r[c_nota]) else None
        color = GRIS if (inv or o <= e or (pv is not None and pv > 0.05)) else ACENTO
        nota = fp(pv) if pv is not None else ""
        filas.append(dict(etiqueta="\n".join(textwrap.wrap(etq, 36)), obs=max(o, 1e-2), esp=max(e, 1e-2),
                          color=color, nota=nota, txt_obs=es(o, 0) if float(o).is_integer() else es(o, 1)))
    fig, ax = plt.subplots(figsize=(figsize[0], max(figsize[1], 0.55 * len(filas) + 1.0)))
    lo = min(min(f["obs"], f["esp"]) for f in filas) / 3
    puntos_obs_esp(ax, filas, xlim=xlim or (lo, max(max(f["obs"], f["esp"]) for f in filas) * 4))
    ax.set_xlabel("conteo (escala logarítmica)", fontsize=9, color=GRIS)
    fig.subplots_adjust(left=0.38, right=0.82)
    guardar(fig, nombre)


@figura
def orden_canonico_invertido():
    ruta, df = _leer_primero("try-11/out/orden_global.csv")
    if df is None:
        return

    def filtro(d):
        for c, v in (("region", "todas"), ("regla", "R2"), ("analisis_hueco", "principal"),
                     ("variante", "todas"), ("alfa", 0.05)):
            cc = col(d, c)
            if cc is not None and (d[cc] == v).any():
                d = d[d[cc] == v]
        return d

    ren = {"S_tam": "tamaños de las 6 unidades", "S_sum": "sumas de las 6 unidades",
           "canonico": "orden canónico", "invertido": "orden invertido"}
    _dots_generico("orden_canonico_invertido", ruta, df, filtro=filtro, renombrar=ren, figsize=(7.0, 3.0))


@figura
def mayor_menor():
    ruta, df = _leer_primero("try-11/out/orden_mayor_menor.csv")
    if df is None:
        return
    c_z = col(df, "z")
    c_est = col(df, "estad", "stat", "prueba", "criterio")
    c_ord = next((c for c in _cols_texto(df) if df[c].astype(str).map(norm).isin(["mayor", "menor"]).any()), None)
    if c_z is None or c_est is None or c_ord is None:
        aviso(f"{ruta}: faltan columnas de z, estadístico u orden. Columnas: {list(df.columns)}")
        return
    for c, v in (("region", "todas"), ("regla", "R2")):
        cc = col(df, c)
        if cc is not None and (df[cc] == v).any():
            df = df[df[cc] == v]
    nombres = {"E_prop": "grupos vecinos en razón 1:1, 2:1 o 10:1", "E_total": "un grupo = suma de los siguientes",
               "E_forma": "grupos vecinos con las mismas cuerdas", "e_prop": "cuerdas vecinas en razón 1:1, 2:1 o 10:1"}
    d = df.sort_values(c_z, ascending=True).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7.0, 0.62 * len(d) + 1.1))
    for i, r in d.iterrows():
        mayor = "mayor" in norm(r[c_ord])
        c = ACENTO if mayor else INK
        ax.barh(i, r[c_z], height=0.58, color=c, zorder=2)
        ax.text(r[c_z] + 0.2, i, f"z = {es(r[c_z], 1)}", va="center", ha="left", fontsize=9, color=c, fontweight="bold")
    ax.set_yticks(range(len(d)))
    ax.set_yticklabels(["\n".join(textwrap.wrap(f"{nombres.get(r[c_est], r[c_est])} ({r[c_ord]})", 34))
                        for _, r in d.iterrows()], fontsize=8.8)
    ax.axvline(1.645, color=GRIS, lw=0.9, ls=(0, (2, 2)), zorder=1)
    ax.text(1.645, len(d) - 0.35, "p = 0,05", color=GRIS, fontsize=8, ha="center", va="bottom")
    ax.set_xlim(0, max(d[c_z].max() * 1.2, 3))
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("z global frente al nulo (desviaciones típicas)", fontsize=9, color=GRIS)
    ax.text(0.99, 0.2, "orden mayor", transform=ax.transAxes, color=ACENTO, fontsize=9, ha="right", fontweight="bold")
    ax.text(0.99, 0.12, "orden menor", transform=ax.transAxes, color=INK, fontsize=9, ha="right", fontweight="bold")
    fig.subplots_adjust(left=0.42)
    guardar(fig, "mayor_menor")


@figura
def formas_cd():
    ruta, df = _leer_primero("try-5-m/out/azar.csv")
    if df is None:
        return

    def filtro(d):
        c_panel, c_var, c_pol = col(d, "panel"), col(d, "variante"), col(d, "politica")
        if c_panel is not None:
            d = d[d[c_panel].astype(str).str.contains("corpus")]
        if c_var is not None and (d[c_var].astype(str) == "completa").any():
            d = d[d[c_var] == "completa"]
        if c_pol is not None:
            sin = d[d[c_pol].isna() | (d[c_pol].astype(str).str.strip() == "")]
            if not sin.empty:
                d = sin
        c_cri = col(d, "criterio")
        if c_cri is not None:
            nombres = {"comp": "composición (pares, 2:1, 10:1)", "color": "color: 2 alternados",
                       "esp": "espacio entre unidades", "orden": "orden mayor (720 perm.)",
                       "p_D": "Fisher por zona (p ≤ 0,01)", "q_D": "ficha con q ≤ 0,10"}
            d = d.copy()
            d[c_cri] = d[c_cri].map(lambda s: nombres.get(s, s))
            d = d[[c for c in d.columns if c in (c_cri, col(d, "observ"), col(d, "esperad"), "p_global")]]
        return d

    _dots_generico("formas_cd", ruta, df, filtro=filtro, figsize=(7.0, 3.4))


# ---------------------------------------------------------------- enfoques finales (29-nov)
@figura
def validacion_kfg():
    """try-12: nuestro detector frente a las sumas publicadas por el Khipu Field Guide."""
    v = leer("try-12/out/validacion_externa.csv")
    r = leer("try-12/out/validacion_resumen.csv")
    if v is None or r is None:
        return
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.2, 3.3), gridspec_kw={"width_ratios": [1.15, 1]})
    x, y = np.log1p(v.kfg_n_sumas_browser.astype(float)), np.log1p(v.n_sumas_R2.astype(float))
    ax.scatter(x, y, s=9, color=ACENTO, alpha=0.45, linewidths=0)
    m = max(x.max(), y.max())
    ax.plot([0, m], [0, m], color=GRIS, lw=0.8, ls="--")
    tk = [0, 1, 5, 20, 100, 300]
    ax.set_xticks(np.log1p(tk)); ax.set_xticklabels(tk)
    ax.set_yticks(np.log1p(tk)); ax.set_yticklabels(tk)
    ax.set_xlabel("sumas publicadas por el KFG (por khipu)")
    ax.set_ylabel("sumas que detectamos (R2)")
    rr = r.set_index("regla")
    ax.text(0.03, 0.95, f"Spearman r = {es(rr.spearman_r['R2'], 2)}\n{int(rr.n_fichas_cruzadas_browser['R2'])} khipus",
            transform=ax.transAxes, va="top", fontsize=9)
    reglas = ["R0", "R2", "R3"]
    nombres = {"R0": "vacío ≠ 0", "R2": "cero verificado", "R3": "sin cuerdas rotas"}
    vals = [rr.recall_sobre_mapeadas[k] * 100 for k in reglas]
    cols = [GRIS, ACENTO, GRIS]
    bx.barh(range(3)[::-1], vals, color=cols, height=0.55)
    for i, (k, val) in enumerate(zip(reglas, vals)):
        bx.text(val + 1, 2 - i, f"{es(val, 1)} %", va="center", fontsize=10,
                color=ACENTO if k == "R2" else INK, fontweight="bold" if k == "R2" else None)
    bx.set_yticks(range(3)[::-1]); bx.set_yticklabels([nombres[k] for k in reglas])
    bx.set_xlim(0, 105); bx.set_xlabel("sumas del KFG recuperadas (%)")
    fig.tight_layout()
    guardar(fig, "validacion_kfg")


@figura
def handedness():
    """try-12: fracción de sumas con el total a la izquierda, real frente a cada nulo (R2)."""
    g = leer("try-12/out/global.csv")
    if g is None:
        return
    d = g[(g.regla == "R2") & (g.region.astype(str).str.upper() == "TODAS")].set_index("nulo")
    fig, ax = plt.subplots(figsize=(6.6, 2.9))
    filas = [("Corpus real", d.f_der_real.iloc[0], 0, ACENTO),
             ("Barajar dentro del grupo (orden menor)", d.f_der_nulo_media["N1g"], d.f_der_nulo_sd["N1g"], GRIS),
             ("Permutar grupos completos (orden mayor)", d.f_der_nulo_media["N_orden_mayor"], d.f_der_nulo_sd["N_orden_mayor"], INK),
             ("Barajar toda la ficha", d.f_der_nulo_media["N1v"], d.f_der_nulo_sd["N1v"], GRIS)]
    for i, (lab, m, sd, c) in enumerate(filas):
        yy = len(filas) - 1 - i
        ax.errorbar(m * 100, yy, xerr=1.96 * sd * 100 if sd else None, fmt="o", color=c, ms=8, capsize=3)
        ax.text(m * 100 + (1.2 if i else 0.9), yy + 0.22, f"{es(m * 100, 1)} %", color=c, fontsize=10,
                fontweight="bold" if i == 0 else None)
    ax.axvline(50, color=GRIS_CLARO, lw=1)
    ax.text(50.1, -0.75, "50/50: sin dirección", color=GRIS, fontsize=8.5)
    ax.set_yticks(range(len(filas))[::-1]); ax.set_yticklabels([f[0] for f in filas])
    ax.set_xlim(48.5, 57); ax.set_ylim(-0.9, len(filas) - 0.4)
    ax.set_xlabel("sumas con el total a la izquierda de sus sumandos (%)")
    fig.tight_layout()
    guardar(fig, "handedness")


ETIQ = {"t11": "orden mayor", "t10p": "Locke/suma", "t9u": "unidad 1 %", "t9b": "bloques",
        "t6": "2+4", "t10f": "formato", "t5mD": "forma D", "t3": "sumas", "t7": "D1–D7",
        "t1m": "6 unidades", "t12": "Ascher", "t5": "color"}


@figura
def top5():
    """Regla preregistrada (docs/hallazgos.md §9): familias de evidencia del top 10."""
    t = leer("docs/top5_final.csv")
    if t is None:
        return
    t = t.head(10)
    cols = [("forma_orden", "Forma y\norden"), ("contabilidad", "Contabilidad\n(con nulos)"),
            ("kfg_sumas", "Sumas del\nKFG"), ("robusto_R3_u_orden_mayor", "Robusto a\nroturas / orden")]
    fig, ax = plt.subplots(figsize=(7.0, 4.3))
    for i, (_, r) in enumerate(t.iterrows()):
        yy = len(t) - 1 - i
        top = i < 5
        for j, (c, _) in enumerate(cols):
            v = r[c]
            on = (isinstance(v, str) and v.strip() != "") or (not isinstance(v, str) and bool(v) and not pd.isna(v)
                                                              and (v is True or (isinstance(v, (int, float)) and v > 0)))
            ax.add_patch(plt.Rectangle((j + 0.06, yy + 0.08), 0.88, 0.84,
                                       color=(ACENTO if top else INK) if on else GRIS_MUY_CLARO, lw=0))
            if on and c in ("forma_orden", "contabilidad"):
                # una etiqueta por línea: en una sola línea, el texto desbordaba la celda y se perdía
                etiquetas = [ETIQ.get(k, k) for k in str(v).split()]
                ax.text(j + 0.5, yy + 0.5, "\n".join(etiquetas), ha="center", va="center", color="white",
                        fontsize=7 if len(etiquetas) == 1 else 6, linespacing=1.0)
            if on and c == "kfg_sumas":
                ax.text(j + 0.5, yy + 0.5, f"{int(v)}", ha="center", va="center", color="white", fontsize=8)
        nombre = f"{r.quipu_id} · {str(r.alias).split(';')[0]}"
        ax.text(-0.1, yy + 0.5, nombre, ha="right", va="center", fontsize=9,
                fontweight="bold" if top else None, color=INK if top else GRIS)
        ax.text(len(cols) + 0.1, yy + 0.5, str(r.region), ha="left", va="center", fontsize=8, color=GRIS)
    for j, (_, lab) in enumerate(cols):
        ax.text(j + 0.5, len(t) + 0.15, lab, ha="center", va="bottom", fontsize=8.5)
    ax.plot([-2.6, len(cols) + 1.2], [len(t) - 5, len(t) - 5], color=GRIS_CLARO, lw=0.8, clip_on=False)
    ax.set_xlim(-2.6, len(cols) + 1.2); ax.set_ylim(0, len(t) + 1.1)
    ax.axis("off")
    fig.tight_layout()
    guardar(fig, "top5")


# ---------------------------------------------------------------- main
def main():
    pedidas = sys.argv[1:] or list(FIGURAS)
    for nombre in pedidas:
        if nombre not in FIGURAS:
            print(f"[?] no existe la figura {nombre}; hay: {', '.join(FIGURAS)}")
            continue
        print(nombre)
        try:
            FIGURAS[nombre]()
        except Exception:  # noqa: BLE001
            print(f"  [error] {nombre} no se pudo generar:")
            traceback.print_exc()
    print(f"\nGeneradas {len(GENERADAS)}/{len(pedidas)}: {', '.join(GENERADAS)}")
    print("MANUAL:", {k: v[1] for k, v in MANUAL.items()})


if __name__ == "__main__":
    main()
