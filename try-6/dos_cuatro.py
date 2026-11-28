"""try-6: la firma "2 + 4" de las 6 categorías locales de Huánuco.

En Huánuco, las 6 categorías locales ocupan dos grupos seguidos:
    G3:  120 60 120 60 | 400 40                 -> el color forma 2 tramos (1 cambio)
    G4:  240 | 40 40 40 60 | 40 | 40 40 40       -> el color forma 4 tramos (3 cambios)

Método (exactamente estos pasos):
  1. GRUPOS: se cortan las cuerdas (nivel 1, en recorded_order) donde cambia okr_group_id.
  2. TRAMOS: dentro de cada grupo se cuenta cuántos tramos forma el color
     (un tramo nuevo cada vez que el color cambia respecto de la cuerda anterior).
     Se cuentan TRAMOS, no colores distintos: G4 tiene 2 colores pero 4 tramos.
     Qué colores son es irrelevante; solo importa dónde cambian.
  3. PAR 2 + 4: se recorren los pares de grupos seguidos (G1-G2, G2-G3, ...):
         if tramos(G_j) == 2 and tramos(G_j+1) == 4  -> hallazgo
     Si alguna cuerda de esos dos grupos no tiene color registrado, el par se descarta
     (un vacío no es un color).
  4. UNA SOLA VEZ: en Huánuco el 2 + 4 aparece una vez. Si un quipu lo tiene 2 o más
     veces, es un formato que se repite (tabla) y se descarta.

Es un criterio determinista (filtro estructural): no hay barajado. Barajar cuerdas o
grupos cambia justo lo que se mide (un 4-2 puede volverse 2-4), así que no aporta.

Uso (desde la raíz del repo):  python try-6/dos_cuatro.py
"""
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "data"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

SQL = """SELECT quipu_id, record_index, recorded_order, total_value, color_pattern, okr_group_id
         FROM cord WHERE okr_level = 1 ORDER BY quipu_id, record_index, recorded_order"""


# ------------------------------------------------------------------ pasos 1-4
def grupos(gid):
    """Paso 1: [(inicio, fin)] de cada grupo (tramos contiguos de okr_group_id)."""
    b, s = [], 0
    for i in range(1, len(gid) + 1):
        if i == len(gid) or gid[i] != gid[s]:
            b.append((s, i))
            s = i
    return b


def tramos(c, a, e):
    """Paso 2: [(inicio, fin)] de cada tramo de color dentro del grupo [a, e)."""
    out, s = [], a
    for i in range(a + 1, e + 1):
        if i == e or c[i] != c[s]:
            out.append((s, i))
            s = i
    return out


def pares_2_4(c, b):
    """Paso 3: pares de grupos seguidos con 2 tramos y luego 4 tramos."""
    out = []
    for j in range(len(b) - 1):
        t1, t2 = tramos(c, *b[j]), tramos(c, *b[j + 1])
        if len(t1) == 2 and len(t2) == 4 and all(c[i] for i in range(b[j][0], b[j + 1][1])):
            out.append((j, t1 + t2))
    return out


def cumple(c, b):
    """Paso 4: el 2 + 4 aparece exactamente una vez."""
    return len(pares_2_4(c, b)) == 1


# ------------------------------------------------------------------ dibujo
def diagrama(titulo, v, c, j, T, b):
    corte = b[j + 1][0]
    filas, cortes = ["", "", ""], []
    for ti, (s, e) in enumerate(T):
        for i in range(s, e):
            celdas = (str(i + 1), "?" if np.isnan(v[i]) else str(int(v[i])), c[i])
            w = max(map(len, celdas))
            if filas[0]:
                sep = " ┊ " if i == corte else (" | " if i == s else " ")
                filas = [f + sep for f in filas]
                if i == s:
                    cortes.append(len(filas[0]))
            filas = [f + x.rjust(w + 1) for f, x in zip(filas, celdas)]
    ini, fin, llaves = [0] + cortes, cortes + [len(filas[0])], ""
    for ti, (s, e) in enumerate(zip(ini, fin)):
        w = e - s - (3 if ti < len(ini) - 1 else 0)
        lab = f"T{ti + 1}"
        llaves += (("└" + lab.center(w - 2, "─") + "┘") if w >= 4 else lab.rjust(w)).ljust(e - s)
    return "\n".join([f"### {titulo} (G{j + 1} ┊ G{j + 2})",
                      "cuerda:" + filas[0], "valor :" + filas[1], "color :" + filas[2],
                      "        " + llaves, ""])


# ------------------------------------------------------------------ main
def main():
    load = lambda db: pd.read_sql(SQL, sqlite3.connect(DATA / db))

    H = load("huanuco/quipus.sqlite")
    sp = pd.read_csv(DATA / "huanuco/model_group_spacing.csv", encoding="utf-8-sig")
    hb = [(int(a) - 1, int(z)) for a, z in zip(sp.first_order, sp.last_order)]
    hv, hc = H.total_value.to_numpy(float), H.color_pattern.fillna("").to_numpy()
    hp = pares_2_4(hc, hb)
    assert cumple(hc, hb), "QU1001 debe cumplir su propia firma"
    dib = [diagrama("QU1001 Huánuco (referencia)", hv, hc, *hp[0], hb)]

    corpus = load("medium/quipus.sqlite")
    corpus = corpus[corpus.quipu_id != "QU1001"]
    fichas, filas = [], []
    for (q, ri), g in corpus.groupby(["quipu_id", "record_index"], sort=False):
        v, c = g.total_value.to_numpy(float), g.color_pattern.fillna("").to_numpy()
        b = grupos(g.okr_group_id.fillna(-1).to_numpy())
        fichas.append((c, b))
        P = pares_2_4(c, b)
        for j, T in P:
            filas.append({"quipu_id": q, "record_index": ri, "n_cuerdas": len(v),
                          "veces_2_4": len(P), "grupos": f"G{j + 1}+G{j + 2}",
                          "tamaños": "-".join(str(e - s) for s, e in T),
                          "valores": " | ".join(" ".join("?" if np.isnan(x) else str(int(x))
                                                         for x in v[s:e]) for s, e in T),
                          "faltantes": int(sum(np.isnan(v[s:e]).sum() for s, e in T)),
                          "seleccionado": len(P) == 1})
            if len(P) == 1:
                dib.append(diagrama(q, v, c, j, T, b))

    R = pd.DataFrame(filas).sort_values(["seleccionado", "faltantes", "quipu_id"],
                                        ascending=[False, True, True])
    R.to_csv(OUT / "hallazgos.csv", index=False)
    (OUT / "diagramas.txt").write_text("\n".join(dib), encoding="utf-8")

    sel = R[R.seleccionado]
    n_any = R.quipu_id.nunique()
    n_sel = sel.quipu_id.nunique()

    resumen = pd.DataFrame([
        {"criterio": "fichas del corpus", "quipus": len(fichas)},
        {"criterio": "2 + 4 al menos una vez", "quipus": n_any},
        {"criterio": "2 + 4 exactamente una vez (seleccionados)", "quipus": n_sel},
        {"criterio": "seleccionados con todos los valores conocidos",
         "quipus": int((sel.faltantes == 0).sum())},
    ])
    resumen.to_csv(OUT / "resumen.csv", index=False)
    print(resumen.to_string(index=False))
    print(f"\n-> {OUT / 'hallazgos.csv'}\n-> {OUT / 'diagramas.txt'}")


if __name__ == "__main__":
    main()
