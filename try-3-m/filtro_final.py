"""try-3-m: filtrado final del top, en 4 pasos, comparando cada zona de 6 unidades con Huánuco.

  1. ORDEN        ¿las 6 unidades tienen tamaños parecidos a los de Huánuco?
                  Huánuco ficha QU1001 (Alejo): 4-2-1-4-1-3.  Documento de 1549 sin el oro y la
                  plata (versión A, books/book-to-sol/quipu-chupachos-1549.md): 2-2-1-4-1-3.
                  Se toma la mejor de las dos. Similitud = 1 - ½·Σ|p_i - q_i| (proporciones).
  2. CROMÁTICO    ¿el color se organiza como en Huánuco? Alejo (charla §9–§10): mínimo de colores,
                  "dos colores para seis categorías", alternando; "tu blanco es mi marrón" (el
                  color concreto no importa). Se mide con el color dominante de cada unidad:
                    alternancia = fracción de unidades i>=3 con color(i) = color(i-2) ≠ color(i-1)
                    economía    = 2 / n.º de colores distintos (1 si usa 2 colores)
                  cromático = promedio de los dos.  Huánuco = 1.
  3. PROPORCIÓN   ¿las sumas de las 6 unidades se reparten como en Huánuco? (valores relativos,
                  no absolutos: Alejo, "no pensar en valores absolutos").
                  Huánuco ficha: 360:440:240:180:40:120. Documento (versión A): 180:440:240:180:40:120.
                  NULL != 0: si una unidad tiene un valor faltante, su suma no se conoce y el paso
                  no se evalúa.
  4. TONOS        ¿los tonos (claro/oscuro) siguen el mismo patrón que el modelo? Cada código Ascher
                  se convierte en luminosidad según su descripción ISCC-NBS (docs/datos.md):
                  white = 1, light/pale = 0,75, moderate/grayish/medium/strong/vivid = 0,5,
                  dark/deep = 0,25. Jaspeados (A:B, A-B) = promedio. Se compara la secuencia de
                  luminosidad de las 6 unidades con la del modelo (AB W AB W AB W = 0,75 1 …)
                  con la correlación de Pearson r. Como "tu blanco es mi marrón", cuenta |r|.
                  Además se reporta si las unidades alternan entre DOS FAMILIAS de color
                  (en Huánuco: marrón [B] y blanco [A]).

  Las conversiones a luminosidad y los pesos iguales de las métricas son SUPOSICIONES DEL EQUIPO.
  Orden de los pasos pedido por el equipo (orden → color → proporción); Alejo prioriza
  posición > valor > color, por eso el puntaje final se reporta por paso y no se mezcla.

Uso (desde la raíz del repo):  python try-3-m/filtro_final.py
"""
import re
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
sys.path.insert(0, str(REPO / "try-1-m"))
from filtro import SQL, VARIANTES, grupos, ficha_huanuco  # noqa: E402

DATA = REPO / "data"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

TAM_REF = {"ficha QU1001": [4, 2, 1, 4, 1, 3], "documento 1549 (A)": [2, 2, 1, 4, 1, 3]}
SUM_REF = {"ficha QU1001": [360, 440, 240, 180, 40, 120],
           "documento 1549 (A)": [180, 440, 240, 180, 40, 120]}
LUZ_MODELO = None   # se calcula con los colores reales de QU1001


# ------------------------------------------------------------------ colores
def diccionario_colores():
    txt = (REPO / "docs" / "datos.md").read_text(encoding="utf-8")
    d = {}
    for code, desc, fam in re.findall(r"([0-9A-Z]{1,2}) = ([a-z ]+?) \[([A-Z])\]", txt):
        if "white" in desc:
            luz = 1.0
        elif "light" in desc or "pale" in desc:
            luz = 0.75
        elif "dark" in desc or "deep" in desc:
            luz = 0.25
        else:
            luz = 0.5
        d[code] = (luz, fam)
    return d


COL = diccionario_colores()


def partes_color(code):
    return [p for p in re.split(r"[:\-| %]+", code or "") if p]


def luz(code):
    xs = [COL[p][0] for p in partes_color(code) if p in COL]
    return float(np.mean(xs)) if xs else np.nan


def familia(code):
    fs = [COL[p][1] for p in partes_color(code) if p in COL]
    return fs[0] if fs else "?"


# ------------------------------------------------------------------ métricas
def sim(a, b):
    a, b = np.array(a, float), np.array(b, float)
    if a.sum() <= 0 or np.isnan(a).any():
        return np.nan
    return float(1 - 0.5 * np.abs(a / a.sum() - b / b.sum()).sum())


def dominante(c, s, e):
    vals, cnt = np.unique(c[s:e], return_counts=True)
    return vals[np.argmax(cnt)]


def medir(v, c, partes):
    tam = [e - s for s, e in partes]
    dom = [dominante(c, s, e) for s, e in partes]
    sums = [v[s:e].sum() if not np.isnan(v[s:e]).any() else np.nan for s, e in partes]
    r = {}
    # 1. orden
    so = {k: sim(tam, ref) for k, ref in TAM_REF.items()}
    r["orden"], r["orden_ref"] = max((x, k) for k, x in so.items())
    r["tamaños"] = "-".join(map(str, tam))
    # 2. cromático
    alt = [dom[i] == dom[i - 2] and dom[i] != dom[i - 1] for i in range(2, 6)]
    n_col = len(set(dom))
    r["alternancia"] = float(np.mean(alt))
    r["n_colores"] = n_col
    r["cromatico"] = round((r["alternancia"] + min(1.0, 2 / n_col)) / 2, 3)
    r["colores"] = " ".join(dom)
    # 3. proporción
    sp = {k: sim(sums, ref) for k, ref in SUM_REF.items()}
    if any(np.isnan(x) for x in sp.values()):
        r["proporcion"], r["proporcion_ref"] = np.nan, "no evaluable (faltantes)"
    else:
        r["proporcion"], r["proporcion_ref"] = max((x, k) for k, x in sp.items())
    r["sumas"] = " ".join("?" if np.isnan(x) else str(int(x)) for x in sums)
    # 4. tonos
    L = np.array([np.nanmean([luz(x) for x in c[s:e]]) if len(c[s:e]) else np.nan for s, e in partes])
    r["luz"] = " ".join("?" if np.isnan(x) else f"{x:.2f}" for x in L)
    if np.isnan(L).any() or np.std(L) == 0:
        r["tonos_r"] = np.nan
    else:
        r["tonos_r"] = round(float(np.corrcoef(L, LUZ_MODELO)[0, 1]), 3)
    r["tonos"] = abs(r["tonos_r"]) if not np.isnan(r["tonos_r"]) else np.nan
    fam = [familia(x) for x in dom]
    r["familias"] = "".join(fam)
    r["dos_familias_alternas"] = len(set(fam)) == 2 and all(fam[i] == fam[i - 2] for i in range(2, 6))
    return r


# ------------------------------------------------------------------ main
def main():
    global LUZ_MODELO
    hv, hc, hb, hsp = ficha_huanuco()
    hh = [h for f in VARIANTES.values() for h in f(hv, hc, hb, hsp) if h["grupos"] == [2, 3]]
    hpart = hh[0]["partes"]
    LUZ_MODELO = np.array([np.mean([luz(x) for x in hc[s:e]]) for s, e in hpart])

    filas = [{"quipu_id": "QU1001", "zona": "G3+G4", "variante": "modelo", "control": True,
              **medir(hv, hc, hpart)}]

    P = pd.read_csv(REPO / "try-2-m" / "out" / "puntajes.csv")
    cand = P[P.criterios_cumplidos >= 2][["quipu_id", "record_index", "zona", "criterios_cumplidos"]]
    extra = pd.DataFrame([{"quipu_id": q, "record_index": 1, "zona": None, "criterios_cumplidos": None}
                          for q in ["QU0136", "QU0287"]])
    cand = pd.concat([cand, extra], ignore_index=True)

    corpus = pd.read_sql(SQL, sqlite3.connect(DATA / "medium/quipus.sqlite"))
    for _, row in cand.iterrows():
        g = corpus[(corpus.quipu_id == row.quipu_id) & (corpus.record_index == row.record_index)]
        v, c = g.total_value.to_numpy(float), g.color_pattern.fillna("").to_numpy()
        b = grupos(g.okr_group_id.fillna(-1).to_numpy())
        sp = np.array([g.group_spacing_cm.iloc[a] for a, _ in b], float)
        for nombre, f in VARIANTES.items():
            for h in f(v, c, b, sp):
                z = "+".join(f"G{k + 1}" for k in h["grupos"])
                if row.zona is not None and z != row.zona:
                    continue
                if len(h["partes"]) != 6:
                    continue
                filas.append({"quipu_id": row.quipu_id, "zona": z, "variante": nombre,
                              "control": row.quipu_id == "QU0287",
                              "criterios_try2m": row.criterios_cumplidos, **medir(v, c, h["partes"])})
    R = pd.DataFrame(filas).drop_duplicates(["quipu_id", "zona"])
    met = ["orden", "cromatico", "proporcion", "tonos"]
    R["pasos_evaluados"] = R[met].notna().sum(axis=1)
    R["promedio"] = R[met].mean(axis=1).round(3)
    # valores < 10 (try-2-m MIN_VAL): con 1–9 las proporciones coinciden por azar
    R["valores_chicos"] = R.sumas.apply(
        lambda s: all(x == "?" or int(x) < 10 * 6 for x in s.split()))
    # primero las zonas evaluadas en los 4 pasos; un paso no evaluable no puede inflar el promedio
    R = R.sort_values(["control", "pasos_evaluados", "valores_chicos", "promedio"],
                      ascending=[False, False, True, False])
    R.to_csv(OUT / "filtro_final.csv", index=False)

    cols = ["quipu_id", "zona", "variante", "criterios_try2m", "tamaños", "orden", "colores",
            "cromatico", "sumas", "proporcion", "luz", "tonos_r", "familias",
            "dos_familias_alternas", "pasos_evaluados", "valores_chicos", "promedio"]
    pd.set_option("display.width", 320)
    pd.set_option("display.max_colwidth", 40)
    for k in ["orden", "cromatico", "proporcion", "tonos", "promedio"]:
        R[k] = R[k].round(3)
    print(R[cols].to_string(index=False))


if __name__ == "__main__":
    main()
