"""try-2-m · C7: ¿el quipu tiene VALORES CALCULADOS (repartos de un total)?

Fuente: Urton y Brezine 2007, p. 371 (books/book-to-sol/README.md §3): las instrucciones del
Estado traen "even decimal values or calculations of values in standard proportional shares";
las cuentas locales traen valores irregulares (41, 89, 53). Julien 1988, p. 264: la asignación
de Huánuco se calculó como porcentajes de un total ideal (4.000).

C7 NO mide parecido con Huánuco; mide el TIPO de registro. Por eso se reporta aparte y no suma
al puntaje de composicion.py.

Dos indicadores por ficha (cuerdas de nivel 1; NULL != 0: los vacíos no se cuentan):
  redondos   fracción de valores conocidos >= 10 que son múltiplos de 10.
             Huánuco (asignación por porcentajes de 4.000) da casi 1.
  tercios    firma de "dividir un total redondo en k partes y redondear":
             hay un valor x = T/k NO entero (T múltiplo de 100 entre 100 y 10.000,
             k en {3, 6, 7, 9}) y aparecen LAS DOS formas de redondearlo (piso y techo)
             en la misma ficha (p. ej. 133 y 134 = 400/3; 666 y 667 = 2.000/3).
             C7_tercios = 1 si hay al menos 2 repartos distintos con las dos formas, de
             100 o más, y explican al menos la mitad de los pares consecutivos (n, n+1)
             >= 100 de la ficha (si no, el quipu tiene tantos pares que algunos caen
             en T/k por azar).
             (suposición del equipo: el conjunto de k, el mínimo de 100, de 2 repartos
             y la mitad de los pares; una primera versión sin estos topes marcaba 106
             fichas, casi todas por 11/12, 14/15 y 33/34.)
  C7 = 1 si C7_tercios = 1.  'tipo' = "calculado (tercios)" / "redondo" (redondos >= 0,8) /
  "irregular" (redondos < 0,5) / "mixto".

Uso (desde la raíz del repo):  python try-2-m/c7_calculados.py
"""
import math
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "data"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

KS = (3, 6, 7, 9)
TOTALES = range(100, 10001, 100)
MIN_VAL = 10
MAX_U = 1000        # unidades candidatas 2..1000
N_UNIDADES = MAX_U - 1
ALFA = 0.001        # corrección de Bonferroni por probar ~1000 unidades (suposición del equipo)
MIN_REPARTO = 100   # repartos de 100 o más: 11/12 (100/9) o 14/15 (100/7) salen solos en quipus de valores chicos

SQL = """SELECT quipu_id, record_index, recorded_order, total_value
         FROM cord WHERE okr_level = 1 ORDER BY quipu_id, record_index, recorded_order"""

# repartos candidatos: (piso, techo) -> "T/k"
REPARTOS = {}
for k in KS:
    for T in TOTALES:
        x = T / k
        if x != int(x):
            REPARTOS.setdefault((math.floor(x), math.ceil(x)), f"{T}/{k}")


def c7(v):
    k = v[~np.isnan(v)]
    k = k[k >= MIN_VAL].astype(int)
    if len(k) < 4:
        return {"n_valores": len(k), "redondos": np.nan, "repartos": 0, "detalle": "",
                "C7_tercios": np.nan, "tipo": "no evaluable"}
    s = set(k.tolist())
    # pares consecutivos (n, n+1) con n >= MIN_REPARTO presentes en la ficha
    pares = [(a, a + 1) for a in s if a >= MIN_REPARTO and a + 1 in s]
    hits = sorted({REPARTOS[p] for p in pares if p in REPARTOS},
                  key=lambda t: int(t.split("/")[0]) / int(t.split("/")[1]))
    redondos = float((k % 10 == 0).mean())          # solo informativo
    # al menos 2 repartos y que expliquen la mayoría de los pares consecutivos
    # (si un quipu tiene muchos pares n, n+1, algunos caerán en T/k por azar)
    tercios = float(len(hits) >= 2 and len(hits) >= 0.5 * len(pares))
    u, cob, p = unidad_dominante(np.array(sorted(s)))   # valores DISTINTOS: un valor repetido no es una unidad
    if tercios:
        tipo = "asignación (repartos)"
    elif p * N_UNIDADES < ALFA:
        tipo = "asignación (unidad propia)"
    else:
        tipo = "sin unidad (posible ejecución)"
    return {"n_valores": len(k), "redondos": round(redondos, 3), "unidad_ficha": u,
            "cobertura_unidad": round(cob, 3), "p_unidad": p, "repartos": len(hits),
            "detalle": ";".join(hits[:6]), "C7_tercios": tercios, "tipo": tipo}


def cola_binomial(n, x, q):
    """P(X >= x) con X ~ Binomial(n, q)."""
    return float(sum(math.comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(x, n + 1)))


def unidad_dominante(k):
    """Unidad u (2..MAX_U) cuyos múltiplos aparecen MÁS de lo esperable entre números
    cualesquiera (donde 1 de cada u es múltiplo de u). Se elige la de menor probabilidad
    de cola; a igualdad, la mayor. Cada quipu tiene la suya (Julien 1988 pp. 264, 268–269:
    la unidad es un porcentaje del total de la provincia: 1 % de 4.000 = 40)."""
    mejor = (1, 0.0, 1.0)
    for u in range(2, min(int(k.max()), MAX_U) + 1):
        x = int((k % u == 0).sum())
        if x < 3:
            continue
        p = cola_binomial(len(k), x, 1 / u)
        if p < mejor[2] or (p == mejor[2] and u > mejor[0]):
            mejor = (u, x / len(k), p)
    return mejor


def main():
    load = lambda db: pd.read_sql(SQL, sqlite3.connect(DATA / db))
    H = load("huanuco/quipus.sqlite")
    filas = [{"quipu_id": "QU1001", "record_index": 1, "control": True,
              **c7(H.total_value.to_numpy(float))}]
    corpus = load("medium/quipus.sqlite")
    corpus = corpus[corpus.quipu_id != "QU1001"]
    for (q, ri), g in corpus.groupby(["quipu_id", "record_index"], sort=False):
        filas.append({"quipu_id": q, "record_index": ri, "control": False,
                      **c7(g.total_value.to_numpy(float))})
    R = pd.DataFrame(filas)
    R.to_csv(OUT / "c7_corpus.csv", index=False)

    C = R[~R.control]
    ev = C[C.tipo != "no evaluable"]
    print(f"Fichas: {len(C)} · evaluables (>= 4 valores >= 10): {len(ev)}")
    print(ev.tipo.value_counts().to_string())
    print("\nQU1001:", R[R.control].iloc[0][["redondos", "unidad_ficha", "cobertura_unidad", "p_unidad", "tipo"]].to_dict())
    print("\nFichas con C7 (tercios):")
    print(ev[ev.C7_tercios == 1].sort_values("repartos", ascending=False)
          [["quipu_id", "record_index", "n_valores", "unidad_ficha", "cobertura_unidad", "repartos", "detalle"]].to_string(index=False))

    # cruzar con el ranking de composición
    P = pd.read_csv(OUT / "puntajes.csv")
    P = P.merge(R[["quipu_id", "record_index", "redondos", "unidad_ficha", "cobertura_unidad", "repartos", "C7_tercios", "tipo"]],
                on=["quipu_id", "record_index"], how="left")
    P.to_csv(OUT / "puntajes_c7.csv", index=False)
    top = P.drop_duplicates("quipu_id").head(10)
    print("\nTop 10 de composición con su tipo:")
    print(top[["orden", "quipu_id", "criterios_cumplidos", "unidad_ficha", "cobertura_unidad", "tipo"]].to_string(index=False))


if __name__ == "__main__":
    main()
