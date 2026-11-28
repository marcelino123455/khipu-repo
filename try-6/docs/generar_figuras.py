"""Genera las figuras TikZ (figs/*.tex) de la presentación de try-6 a partir de los datos.

Uso (desde la raíz del repo):  python try-6/docs/generar_figuras.py
"""
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from dos_cuatro import DATA, SQL, grupos, pares_2_4, tramos  # noqa: E402

FIGS = HERE / "figs"
FIGS.mkdir(exist_ok=True)
FILL = ["verde1", "verde4"]          # tramos alternos: el color real no importa, solo el cambio
BS = "\\"                            # barra invertida para los comandos LaTeX


def alto(val, vmax):
    return 0.35 + 1.6 * np.sqrt(val / vmax) if np.isfinite(val) else 0.6


def cuerda(x, val, code, fill, vmax, numeros=True):
    h = alto(val, vmax)
    dash = ",dashed" if not np.isfinite(val) else ""
    t = "?" if not np.isfinite(val) else str(int(val))
    code = (code or "-").replace("%", BS + "%").replace("_", BS + "_").replace("#", BS + "#")
    out = [f"{BS}draw[fill={fill},draw=verdeosc{dash}] ({x - 0.17:.2f},0) rectangle ({x + 0.17:.2f},{-h:.2f});"]
    if numeros:
        out += [f"{BS}node[font={BS}fontsize{{5}}{{5}}{BS}selectfont,below] at ({x:.2f},{-h:.2f}) {{{t}}};",
                f"{BS}node[font={BS}fontsize{{3.5}}{{3.5}}{BS}selectfont,gray] at ({x:.2f},0.22) {{{code}}};"]
    return out


def zona(nombre, v, c, j, T, b, nombres=None):
    """Par de grupos 2+4: cuerdas coloreadas por tramo, hueco entre grupos, llaves T1..T6."""
    corte = b[j + 1][0]
    vmax = np.nanmax(v[T[0][0]:T[-1][1]])
    xs, x = {}, 0.0
    for s, e in T:
        for i in range(s, e):
            if i == corte:
                x += 0.6
            xs[i] = x
            x += 0.5
    out = [f"{BS}draw[line width=3pt,brown!60!black] (-0.4,0) -- ({x - 0.1:.2f},0);"]
    for ti, (s, e) in enumerate(T):
        for i in range(s, e):
            out += cuerda(xs[i], v[i], c[i], FILL[ti % 2], vmax)
        a, z = xs[s] - 0.2, xs[e - 1] + 0.2
        lab = f"T{ti + 1}" + (BS + BS + nombres[ti] if nombres else "")
        out.append(f"{BS}draw[verdeosc,thick] ({a:.2f},-2.45) -- ({a:.2f},-2.55) -- ({z:.2f},-2.55) -- ({z:.2f},-2.45);")
        out.append(f"{BS}node[font={BS}fontsize{{5}}{{6}}{BS}selectfont,align=center,below] at ({(a + z) / 2:.2f},-2.55) {{{lab}}};")
    xc = (xs[corte - 1] + xs[corte]) / 2
    out.append(f"{BS}draw[malo,dashed,thick] ({xc:.2f},0.5) -- ({xc:.2f},-2.4);")
    out.append(f"{BS}node[font={BS}scriptsize{BS}bfseries,verdeosc,anchor=east] at ({xc - 0.1:.2f},0.7) {{G{j + 1}: 2 tr.}};")
    out.append(f"{BS}node[font={BS}scriptsize{BS}bfseries,verdeosc,anchor=west] at ({xc + 0.1:.2f},0.7) {{G{j + 2}: 4 tr.}};")
    (FIGS / f"{nombre}.tex").write_text("\n".join(out), encoding="utf-8")


def completo(nombre, v, c, b, marcar=None):
    """Quipu entero: grupos en recuadros y n.º de tramos de color debajo de cada grupo."""
    vmax = np.nanmax(v)
    out, x = [], 0.0
    for gi, (a, e) in enumerate(b):
        T = tramos(c, a, e)
        x0 = x
        for ti, (s, z) in enumerate(T):
            for i in range(s, z):
                out += cuerda(x, v[i], c[i], FILL[ti % 2], vmax, numeros=False)
                x += 0.42
        x1 = x - 0.42
        col = "malo" if marcar and gi in marcar else "verdeosc"
        out.append(f"{BS}draw[{col},thick,rounded corners=2pt] ({x0 - 0.25:.2f},0.42) rectangle ({x1 + 0.25:.2f},-2.3);")
        out.append(f"{BS}node[font={BS}scriptsize{BS}bfseries,{col}] at ({(x0 + x1) / 2:.2f},0.65) {{G{gi + 1}}};")
        out.append(f"{BS}node[font={BS}scriptsize{BS}bfseries,{col}] at ({(x0 + x1) / 2:.2f},-2.6) {{{len(T)}}};")
        x += 0.55
    out.insert(0, f"{BS}draw[line width=3pt,brown!60!black] (-0.4,0) -- ({x - 0.3:.2f},0);")
    (FIGS / f"{nombre}.tex").write_text("\n".join(out), encoding="utf-8")


def main():
    load = lambda db: pd.read_sql(SQL, sqlite3.connect(DATA / db))
    H = load("huanuco/quipus.sqlite")
    sp = pd.read_csv(DATA / "huanuco/model_group_spacing.csv", encoding="utf-8-sig")
    hb = [(int(a) - 1, int(z)) for a, z in zip(sp.first_order, sp.last_order)]
    hv, hc = H.total_value.to_numpy(float), H.color_pattern.fillna("").to_numpy()
    completo("huanuco_completo", hv, hc, hb, marcar={2, 3})
    (j, T), = pares_2_4(hc, hb)
    zona("huanuco_zona", hv, hc, j, T, hb,
         ["Extract.", "Tejed.", "Past.", "Product.", "Caz.", "Artes."])

    corpus = load("medium/quipus.sqlite")
    for q in ["QU0136", "QU0101", "QU0226", "QU0552", "QU0009"]:
        g = corpus[(corpus.quipu_id == q) & (corpus.record_index == 1)]
        v, c = g.total_value.to_numpy(float), g.color_pattern.fillna("").to_numpy()
        b = grupos(g.okr_group_id.fillna(-1).to_numpy())
        for k, (j, T) in enumerate(pares_2_4(c, b)):
            zona(f"{q}_{k}", v, c, j, T, b)
    print("->", FIGS)


if __name__ == "__main__":
    main()
