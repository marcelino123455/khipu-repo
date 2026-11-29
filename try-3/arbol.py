"""try-3: el ÁRBOL DE SUMAS de Huánuco, medido sobre los GRUPOS de cada quipu.

Idea (simple): Huánuco es "partes que suman un todo", organizado en grupos de cuerdas.
    400+400 | 150 150 200 200 | 120 60 120 60 400 40 | 240 40 ... | 68 40 40 | 500 | 500
      G1          G2                   G3                 G4           G5       G6    G7
      800         700                  800                580          148      500   500
    Estatal = G1+G2 (+G6) = 1500 (+500)    Local = G3+G4 (+G7) = 1380 (+500)

Unidad = el GRUPO (posición > valor > color, como pidió el jurado). Tres reglas que
puntúan, cada una de 0 a 1, todas comparadas contra lo que da la referencia con el mismo código.

Referencia = QU1001 depurado, G1-G4 (estatal 800 + 700, local 800 + 580). Se quitan:
  - G6-G7, el cierre 500/500: en la costa (el 90-98 % del corpus) no se espera;
  - G5 (68 40 40): el 68 y las cuerdas azules y verdes quedan fuera del modelo básico (charla de
    etnohistoria; docs/hallazgos.md §2).
Hasta el 28-nov la referencia era QU1001 completo: R2 contaba G6 = G7 = 500 como subtotal y R3
dejaba fuera los 2 últimos grupos de cada ficha, es decir, seguía suponiendo el cierre.

  R1 pares        cuerdas vecinas del mismo grupo con igual valor   (400/400, 150/150, 200/200)
  R2 subtotales   grupos que tienen otro grupo con igual suma         (G1 = G3 = 800)
  R3 mitades      la ficha entera se parte EN UN LÍMITE DE GRUPO
                  en dos mitades de suma parecida                     (1500 | 1380)

Score = media de las reglas evaluables (mín. 2 de 3). Además se reportan, SIN puntuar:
  R4 cierre       las 2 últimas cuerdas son iguales y dominan al cuerpo (500/500 > todo).
                  Puntuaba hasta el 28-nov. Se quitó del score porque Alejo Rojas, en la charla de
                  etnohistoria, dice que en la costa (el 90-98 % del corpus) no se espera el cierre:
                  "En los quipus de la costa no deberían estar esas dos categorías (guerra y
                  agricultores del cierre)" (docs/fuentes/yt-vid/transcripcion-limpia.md).
  R5 cuerda-suma  alguna cuerda = suma exacta de un grupo entero (contabilidad tipo Puruchuco;
                  QU1001 no la tiene: sus totales son implícitos). Se compara en el control de
                  Puruchuco, con la jerarquía publicada por Urton y Brezine (docs/lecturas.md §3).

Datos: NULL != 0 (un grupo con faltantes no tiene suma), orden por recorded_order,
ficha = (quipu_id, record_index), QU1001 no compite. Relaciones con valores < MIN_VAL
no cuentan (con valores de 1-9 "iguales" o "suma" ocurre por azar; QU1001 usa >= 40).

Validación: se barajan las cuerdas de cada ficha (valor y color juntos) manteniendo los
tamaños de los grupos, N_PERM = 4999 veces, semilla fija; p por ficha, BH sobre todas las fichas
evaluables, y test global. (Hasta el 28-nov eran 499 permutaciones y un paso fino de 4999 solo en
el top 20, hecho fuera del script; con 499, p no baja de 1/500 y BH no deja pasar a nadie.)

Uso (desde la raíz del repo):  python try-3/arbol.py
"""
import sqlite3
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "data"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

SEED = 2026
N_PERM = 4999
MIN_CORDS = 8
MIN_VAL = 10      # una relación (par, subtotal, cierre, suma) solo cuenta si los valores son >= 10
TOL = 0.05        # "igual" = diferencia <= 5 % (y al menos 1 unidad)
TOP = 20
REF_GRUPOS = 4                                        # QU1001 depurado: G1-G4 (ver docstring)
RULES = ["R1_pares", "R2_subtotales", "R3_mitades"]   # las que puntúan
INFO = ["R4_cierre"]                                    # se calcula y se reporta, no puntúa
MIN_RULES = 2
# Jerarquía publicada de Puruchuco (Urton y Brezine 2005, 2007; docs/lecturas.md §3). En el corpus,
# UR064, UR066 y UR067 figuran como "Huaquerones", y UR077 (QU0301) no es parte de la jerarquía.
PURUCHUCO = {"QU0287": "UR063 · nivel I", "QU0297": "UR073 · nivel I",
             "QU0288": "UR064 · nivel II", "QU0292": "UR068 · nivel II",
             "QU0290": "UR066 · nivel III", "QU0291": "UR067 · nivel III"}

SQL = """SELECT quipu_id, record_index, recorded_order, total_value, color_pattern,
                okr_group_id, group_spacing_cm
         FROM cord WHERE okr_level = 1 ORDER BY quipu_id, record_index, recorded_order"""


def eq(a, b):
    return abs(a - b) <= max(1.0, TOL * max(a, b))


# ------------------------------------------------------------------ reglas
def group_bounds(gid):
    """Grupos = tramos contiguos con el mismo okr_group_id. Devuelve [(ini, fin)]."""
    b, s = [], 0
    for i in range(1, len(gid) + 1):
        if i == len(gid) or gid[i] != gid[s]:
            b.append((s, i))
            s = i
    return b


def rules(v, bounds, info=True):
    """v: valores (NaN = desconocido); bounds: grupos. Devuelve dict de reglas crudas.
    Con info=False solo calcula lo que puntúa (R1-R3): es lo que usan las permutaciones."""
    S = [v[a:b].sum() if not np.isnan(v[a:b]).any() else np.nan for a, b in bounds]
    r = {}

    # R1 pares: vecinas dentro del mismo grupo, ambas conocidas y >= MIN_VAL
    tot = hit = 0
    for a, b in bounds:
        for i in range(a, b - 1):
            x, y = v[i], v[i + 1]
            if np.isnan(x) or np.isnan(y) or min(x, y) < MIN_VAL:
                continue
            tot += 1
            hit += x == y
    r["R1_pares"] = hit / tot if tot >= 3 else np.nan

    # R2 subtotales: fracción de grupos (suma completa >= MIN_VAL) con otro grupo de igual suma
    ok = [i for i, s in enumerate(S) if not np.isnan(s) and s >= MIN_VAL]
    if len(ok) >= 3:
        part = sum(any(eq(S[i], S[j]) for j in ok if j != i) for i in ok)
        r["R2_subtotales"] = part / len(ok)
    else:
        r["R2_subtotales"] = np.nan

    # R3 mitades: todos los grupos de la ficha (ya no se apartan 2 grupos finales de cierre);
    # corte solo en límites de grupo
    body = S
    if len(body) >= 2 and not np.isnan(body).any() and sum(body) > 0:
        c = np.cumsum(body)[:-1]
        r["R3_mitades"] = float((1 - np.abs(2 * c - sum(body)) / sum(body)).max())
        r["_corte_tras_grupo"] = int(np.argmax(1 - np.abs(2 * c - sum(body)))) + 1
    else:
        r["R3_mitades"] = np.nan
    if not info:
        return r

    # R4 cierre (informativo, no puntúa): 2 últimas cuerdas iguales, >= MIN_VAL, y dominan al cuerpo
    a, b = v[-2], v[-1]
    rest = v[:-2][~np.isnan(v[:-2])]
    if np.isnan(a) or np.isnan(b) or len(rest) < 3:
        r["R4_cierre"] = np.nan
    elif min(a, b) < MIN_VAL:
        r["R4_cierre"] = 0.0
    else:
        sim = 1 - abs(a - b) / max(a, b)
        r["R4_cierre"] = sim * float((rest < min(a, b)).mean())

    # R5 cuerda-suma (no puntúa): cuerda >= MIN_VAL igual a la suma exacta de OTRO grupo entero (>=2 cuerdas)
    hits = []
    for gi, (ga, gb) in enumerate(bounds):
        if gb - ga < 2 or np.isnan(S[gi]) or S[gi] < MIN_VAL:
            continue
        for i in range(len(v)):
            if not (ga <= i < gb) and v[i] == S[gi]:
                hits.append(f"c{i + 1}={int(S[gi])}=G[{ga + 1}-{gb}]")
    r["R5_cuerda_suma"] = ";".join(hits)
    r["_sumas_grupo"] = [None if np.isnan(s) else int(s) for s in S]
    return r


def score(r, ref):
    """Cada regla normalizada contra QU1001 (1 = tan Huánuco como Huánuco)."""
    vals = [min(r[k] / ref[k], 1.0) if ref[k] > 0 else np.nan for k in RULES if not np.isnan(r[k])]
    return float(np.mean(vals)) if len(vals) >= MIN_RULES else np.nan


def p_perm(v, bounds, s, ref, n, rng):
    """Barajar cuerdas con los tamaños de grupo fijos; devuelve (p, nulo sin NaN)."""
    null = np.array([score(rules(v[p], bounds, info=False), ref)
                     for p in (rng.permutation(len(v)) for _ in range(n))])
    null = null[~np.isnan(null)]
    return (1 + (null >= s).sum()) / (1 + len(null)), null


# ------------------------------------------------------------------ datos
def load(db):
    return pd.read_sql(SQL, sqlite3.connect(db))


def huanuco(n_grupos=REF_GRUPOS):
    """QU1001 recortado a sus n_grupos primeros grupos (por defecto, G1-G4: el modelo depurado)."""
    h = load(DATA / "huanuco/quipus.sqlite")
    sp = pd.read_csv(DATA / "huanuco/model_group_spacing.csv", encoding="utf-8-sig")
    v = h.total_value.to_numpy(float)
    bounds = [(int(a) - 1, int(b)) for a, b in zip(sp.first_order, sp.last_order)][:n_grupos]
    return v[:bounds[-1][1]], bounds


def bh(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    q = p[o] * len(p) / np.arange(1, len(p) + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty_like(q)
    out[o] = np.minimum(q, 1)
    return out


def main():
    hv, hb = huanuco()
    ref = rules(hv, hb)
    print(f"QU1001 depurado, G1-G{REF_GRUPOS} (referencia):", {k: round(float(ref[k]), 3) for k in RULES},
          "| sumas por grupo:", ref["_sumas_grupo"], "| corte tras G", ref["_corte_tras_grupo"])
    print("Control: score de QU1001 contra sí mismo =", round(score(ref, ref), 3))

    corpus = load(DATA / "medium/quipus.sqlite")
    corpus = corpus[corpus.quipu_id != "QU1001"]
    meta = pd.read_sql("SELECT quipu_id, alias, provenance, museum FROM quipu",
                       sqlite3.connect(DATA / "medium/quipus.sqlite"))

    rng = np.random.default_rng(SEED)
    rows = []
    for (q, ri), g in corpus.groupby(["quipu_id", "record_index"], sort=False):
        v = g.total_value.to_numpy(float)
        if len(v) < MIN_CORDS:
            rows.append({"quipu_id": q, "record_index": ri, "n_cuerdas": len(v),
                         "no_evaluable": f"menos de {MIN_CORDS} cuerdas"})
            continue
        bounds = group_bounds(g.okr_group_id.to_numpy())
        r = rules(v, bounds)
        s = score(r, ref)
        row = {"quipu_id": q, "record_index": ri, "n_cuerdas": len(v), "n_grupos": len(bounds),
               "cobertura_valor": round(float((~np.isnan(v)).mean()), 3),
               **{k: r[k] for k in RULES + INFO}, "score": s,
               "n_reglas": int(sum(not np.isnan(r[k]) for k in RULES)),
               "R5_cuerda_suma": r["R5_cuerda_suma"], "sumas_grupo": r["_sumas_grupo"],
               "corte_tras_grupo": r.get("_corte_tras_grupo")}
        if np.isnan(s):
            row["no_evaluable"] = (f"menos de {MIN_RULES} de {len(RULES)} reglas evaluables "
                                   f"(faltantes o valores < {MIN_VAL})")
        else:
            # permutación: barajar cuerdas, grupos (tamaños) fijos
            row["p"], null = p_perm(v, bounds, s, ref, N_PERM, rng)
            row["perm_media"] = float(null.mean()) if len(null) else np.nan
            row["_null"] = null
        rows.append(row)

    D = pd.DataFrame(rows).merge(meta, on="quipu_id", how="left")
    E = D[D.no_evaluable.isna()].copy()
    E["q_bh"] = bh(E.p)
    print(f"\nFichas: {len(D)} | evaluables: {len(E)} | no evaluables: {D.no_evaluable.notna().sum()}")

    # test global: ¿cuántas fichas superan el percentil 90 de los scores, real vs barajado?
    thr = np.nanpercentile(E.score, 90)
    real = int((E.score >= thr).sum())
    nulls = np.array([sum((n[k] >= thr) for n in E._null if len(n) > k) for k in range(N_PERM)])
    p_glob = (1 + (nulls >= real).sum()) / (1 + N_PERM)
    print(f"Test global: fichas con score >= {thr:.3f} (p90): real = {real}, "
          f"barajado = {nulls.mean():.1f} ± {nulls.std():.1f}, p = {p_glob:.3f}")

    E = E.sort_values(["score", "p"], ascending=[False, True])
    cols = ["quipu_id", "alias", "provenance", "n_cuerdas", "n_grupos", "cobertura_valor",
            *RULES, "n_reglas", "score", "perm_media", "p", "q_bh", *INFO, "R5_cuerda_suma"]
    E.drop(columns="_null").to_csv(OUT / "ranking.csv", index=False)
    D[D.no_evaluable.notna()].drop(columns="_null", errors="ignore").to_csv(OUT / "no_evaluables.csv", index=False)

    best = E[(E.q_bh <= 0.10)].drop_duplicates("quipu_id")
    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 40)
    print(f"\nTop {TOP} por score (todas):")
    print(E[cols].head(TOP).round(3).to_string(index=False))
    print(f"\nCandidatos con q <= 0.10 ({len(best)}; {N_PERM} permutaciones por ficha, semilla {SEED}):")
    print(best[cols].head(TOP).round(3).to_string(index=False))
    print(f"Con las {len(RULES)} reglas evaluables: {int((E.n_reglas == len(RULES)).sum())} de {len(E)} fichas; "
          f"{int((best.n_reglas == len(RULES)).sum())} de {len(best)} candidatos.")

    # control positivo: la jerarquía publicada de Puruchuco debería mostrar contabilidad (R5).
    # Mismo denominador en los dos lados: fichas con >= MIN_CORDS cuerdas, donde R5 se calcula.
    P = D[D.quipu_id.isin(list(PURUCHUCO))].assign(nivel=lambda x: x.quipu_id.map(PURUCHUCO))
    print("\nControl positivo Puruchuco, jerarquía de Urton y Brezine (R5 cuerda-suma):")
    print(P[["quipu_id", "nivel", "provenance", "n_cuerdas", "score", "R5_cuerda_suma",
             "no_evaluable"]].to_string(index=False))
    con_r5 = D.n_cuerdas >= MIN_CORDS
    r5 = D.R5_cuerda_suma.fillna("").astype(bool)
    es_p = D.quipu_id.isin(list(PURUCHUCO))
    k1, n1 = int(r5[es_p & con_r5].sum()), int((es_p & con_r5).sum())
    k0, n0 = int(r5[~es_p & con_r5].sum()), int((~es_p & con_r5).sum())
    f0 = k0 / n0   # cola binomial: ¿cuántas fichas de Puruchuco con R5 saldrían a la tasa del resto?
    p_bin = sum(comb(n1, k) * f0 ** k * (1 - f0) ** (n1 - k) for k in range(k1, n1 + 1))
    print(f"R5 en Puruchuco: {k1}/{n1} ({k1 / n1:.0%}) | resto del corpus: {k0}/{n0} ({k0 / n0:.0%}) "
          f"| P(>= {k1} de {n1} a la tasa del resto) = {p_bin:.2f}")
    print("Las relaciones publicadas de Puruchuco son ENTRE quipus (sumas posición por posición, "
          "duplicados);\ntry-3 solo mira dentro de cada ficha y no las mide. Las recupera try-9.")

    # procedencia: ¿los candidatos se concentran en centros administrativos incas?
    E["top"] = E.score >= thr
    pv = E.groupby(E.provenance.fillna("(desconocida)")).agg(n=("score", "size"), en_p90=("top", "sum"))
    print("\nProcedencias con fichas en el p90:\n" + pv[pv.en_p90 > 0].sort_values("en_p90", ascending=False).to_string())

    # comparación con try-1 y try-2
    prev = {}
    t1 = ROOT.parent / "try-1/results/ranking.csv"
    if t1.exists():
        x = pd.read_csv(t1)
        prev["try1_p<=.05"] = set(x[(x.no_evaluable.isna()) & (x.p_perm <= 0.05)].quipu_id)
    for ref_name in ("completa", "depurada"):
        f = ROOT.parent / f"try-2/out/{ref_name}/permutaciones_top.csv"
        if f.exists():
            x = pd.read_csv(f)
            prev[f"try2_{ref_name}"] = set(x[x.significativo].quipu_id)
    print("\nCandidatos try-3 (q<=0.10) que también salen en:")
    for q in best.quipu_id.head(TOP):
        tags = [k for k, s in prev.items() if q in s]
        print(f"  {q}: {', '.join(tags) or '-'}")
    for q in ["QU0175", "QU0300", "QU0329", "QU0055"]:
        x = D[D.quipu_id == q].iloc[0]
        rk = (E.reset_index(drop=True).quipu_id == q).idxmax() + 1 if q in set(E.quipu_id) else None
        print(f"  [{q}] puesto try-3: {rk} | score {x.get('score')} | p {x.get('p')} | "
              f"R5 {x.get('R5_cuerda_suma')} | {x.get('no_evaluable')}")


if __name__ == "__main__":
    main()
