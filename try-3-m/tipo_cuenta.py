"""try-3-m · Paso 0: TIPO DE CUENTA como filtro, y cómo rinde sobre nuestros resultados.

Tipo (de try-2-m/c7_calculados.py, Urton y Brezine 2007 p. 371; Julien 1988 p. 264):
  asignación = tiene una UNIDAD PROPIA dominante (sus múltiplos aparecen más de lo esperable
               por azar, Bonferroni) o repartos de totales redondos. Cada quipu tiene su unidad
               (Julien 1988 pp. 264, 268–269: 1 % del total de la provincia).
  sin unidad = valores sin unidad dominante: posible cuenta de ejecución u otro género

Rendimiento como filtro: ¿qué fracción de cada etapa es del tipo "asignación"?
  corpus evaluable → candidatos con forma (try-1-m) → 2+ criterios de contabilidad (try-2-m) → top 5
Si el tipo acompaña al parecido, la fracción de "asignación" debería subir en cada etapa.

Salidas: out/tipo_cuenta.csv, out/tipo_cuenta.png

Uso (desde la raíz del repo):  python try-3-m/tipo_cuenta.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

TIPO = {"asignación (unidad propia)": "asignación", "asignación (repartos)": "asignación",
        "sin unidad (posible ejecución)": "sin unidad", "no evaluable": "no evaluable"}
COLOR = {"asignación": "#1b7837", "sin unidad": "#8c510a", "no evaluable": "#bdbdbd"}
ORDEN = ["asignación", "sin unidad", "no evaluable"]


def main():
    c7 = pd.read_csv(REPO / "try-2-m/out/c7_corpus.csv")
    c7["tipo_cuenta"] = c7.tipo.map(TIPO)
    corpus = c7[~c7.control]
    huanuco = c7[c7.control].iloc[0]

    h1 = pd.read_csv(REPO / "try-1-m/out/hallazgos.csv")
    p2 = pd.read_csv(REPO / "try-2-m/out/puntajes.csv")
    best = p2.groupby(["quipu_id", "record_index"]).criterios_cumplidos.max().reset_index()

    etapas = {
        "Corpus\n(587 fichas)": corpus,
        "Forma de 6 unidades\n(try-1-m)": corpus.merge(
            h1[h1.quipu_id != "QU1001"][["quipu_id", "record_index"]].drop_duplicates()),
        "2+ criterios de\ncontabilidad (try-2-m)": corpus.merge(
            best[best.criterios_cumplidos >= 2][["quipu_id", "record_index"]]),
        "Top 5\n(try-2-m)": corpus.merge(
            best.sort_values("criterios_cumplidos", ascending=False)
            .merge(p2.drop_duplicates("quipu_id")[["quipu_id", "orden"]])
            .sort_values("orden").head(5)[["quipu_id", "record_index"]]),
    }
    filas = []
    for nombre, df in etapas.items():
        n = len(df)
        cnt = df.tipo_cuenta.value_counts()
        ev = n - cnt.get("no evaluable", 0)
        filas.append({"etapa": nombre.replace("\n", " "), "fichas": n,
                      **{t: int(cnt.get(t, 0)) for t in ORDEN},
                      "pct_asignacion_evaluables": round(100 * cnt.get("asignación", 0) / ev, 1) if ev else np.nan})
    T = pd.DataFrame(filas)
    T.to_csv(OUT / "tipo_cuenta.csv", index=False)
    print(T.to_string(index=False))

    # -------- figura
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 6), gridspec_kw={"width_ratios": [1, 1.25]})

    # A: composición por etapa (100 %)
    x = np.arange(len(etapas))
    base = np.zeros(len(etapas))
    for t in ORDEN:
        frac = np.array([r[t] / r["fichas"] for r in filas])
        a1.bar(x, frac, bottom=base, color=COLOR[t], label=t, edgecolor="white")
        for i, (f, b) in enumerate(zip(frac, base)):
            if f > 0.06:
                a1.text(i, b + f / 2, f"{filas[i][t]}", ha="center", va="center", fontsize=9,
                        color="white" if t != "no evaluable" else "black")
        base += frac
    for i, r in enumerate(filas):
        a1.text(i, 1.02, f"{r['pct_asignacion_evaluables']:.0f} % asign.", ha="center", fontsize=9,
                fontweight="bold", color=COLOR["asignación"])
    a1.set_xticks(x)
    a1.set_xticklabels(list(etapas), fontsize=9)
    a1.set_ylim(0, 1.1)
    a1.set_ylabel("fracción de fichas")
    a1.set_title("A. Tipo de cuenta en cada etapa del filtrado", loc="left")
    a1.legend(loc="lower right", fontsize=8, framealpha=0.9)

    # B: forma (criterios try-2-m) vs cobertura de la unidad propia, para los candidatos de try-1-m
    cand = etapas["Forma de 6 unidades\n(try-1-m)"].merge(best, how="left").fillna({"criterios_cumplidos": 0})
    rng = np.random.default_rng(2026)
    for t in ORDEN:
        d = cand[cand.tipo_cuenta == t]
        a2.scatter(d.cobertura_unidad.fillna(-0.05), d.criterios_cumplidos + rng.uniform(-0.15, 0.15, len(d)),
                   s=40, color=COLOR[t], label=t, edgecolor="k", linewidth=0.3)
    a2.scatter([huanuco.cobertura_unidad], [4], marker="*", s=350, color="gold", edgecolor="k", zorder=5)
    a2.annotate("QU1001 Huánuco", (huanuco.cobertura_unidad, 4), xytext=(-110, -4), textcoords="offset points",
                fontsize=9, fontweight="bold")
    desp = {"QU0552": (-40, 14), "QU0506": (8, -14), "QU0184": (-20, 12), "QU0418": (-60, 12),
            "QU0136": (6, 6), "QU0030": (6, 10), "QU0492": (-95, 12)}
    for q, off in desp.items():
        r = cand[cand.quipu_id == q]
        if len(r):
            r = r.iloc[0]
            a2.annotate(f"{q} (u={int(r.unidad_ficha)}, {r.tipo_cuenta})", (r.cobertura_unidad, r.criterios_cumplidos), xytext=off,
                        textcoords="offset points", fontsize=8,
                        arrowprops=dict(arrowstyle="-", lw=0.5, color="gray"))
    a2.set_xlabel("fracción de valores distintos que son múltiplos de su unidad dominante u  ·  -0,05 = no evaluable")
    a2.set_ylabel("criterios de contabilidad cumplidos (try-2-m, 0–4)")
    a2.set_ylim(-0.4, 4.5)
    a2.set_xlim(-0.1, 1.05)
    a2.set_title("B. Parecido contable frente a tipo de cuenta (100 candidatos de try-1-m)", loc="left")
    a2.legend(loc="upper left", fontsize=8)

    fig.suptitle("Paso 0 · ¿Filtrar por tipo de cuenta? Huánuco es una asignación (unidad propia u = 20)",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUT / "tipo_cuenta.png", dpi=130)
    print("->", OUT / "tipo_cuenta.png")


if __name__ == "__main__":
    main()
