"""
Firma del modelo de Huánuco (QU1001) y su búsqueda en el corpus Open Quipu.

Idea: no comparamos valores exactos (ningún quipu real tendrá 400, 400, 150...),
comparamos la ESTRUCTURA del modelo convertida en reglas medibles:

  Motivo principal (estructura del modelo):
      [ Bloque A ] [ Bloque B ] (relleno opcional) [c1] [c2]
      Huánuco:  A = G1+G2 = 1500 · B = G3+G4 = 1380 · relleno = G5 · c1 = c2 = 500
      Se mide:
        cierre    c1 ≈ c2                           (500 = 500)
        dominio   c1, c2 >= toda cuerda de A y B    (500 > 400)
        proporción c/A ≈ c/B ≈ 1/3                  (500/1500, 500/1380)
        balance   A + c1 ≈ B + c2                   (2000 vs 1880)
        sub-bloque A y B se abren con un sub-bloque similar (G1 = G3 = 800)
        relevancia c1, c2 están entre las cuerdas más grandes de la ficha (percentil;
                   evita encajes triviales del tipo 1,1,1 | 1,1,1 | 2,2)

  Rasgos secundarios (comparados con los que tiene QU1001 medidos con el MISMO código):
        pares     tasa de cuerdas contiguas con el mismo valor (400/400, 150/150...)
        tríos     fracción de cuerdas en series de >= 3 del mismo color
        jaspeado  existe un par gemelo donde una cuerda es jaspeada (W:KB en 2 y 26)
        grupos    homogeneidad de color dentro de cada grupo

Reglas de datos: NULL nunca es 0 (un bloque con NULL no es evaluable), se respeta
recorded_order, cada ficha (quipu_id + record_index) es una unidad, QU1001 queda
fuera del ranking.
"""
from __future__ import annotations

import math
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEDIUM = ROOT / "data" / "medium" / "quipus.sqlite"
HUANUCO = ROOT / "data" / "huanuco" / "quipus.sqlite"

MAX_GRUPOS_BLOQUE = 6   # cuántos grupos puede tener cada bloque A o B
MAX_RELLENO = 8         # cuántas cuerdas de "relleno" puede haber entre B y c1 (G5 tiene 3)
MIN_CUERDAS = 8         # fichas más cortas no pueden contener la estructura
PESO_MOTIVO = 0.6


@dataclass
class Ficha:
    quipu_id: str
    record_index: int
    okr_id: str
    valores: list          # int o None, en recorded_order
    colores: list          # str o None
    grupos: list           # okr_group_id por cuerda
    espaciado: dict = field(default_factory=dict)  # grupo -> cm (una vez por grupo)


# ---------------------------------------------------------------- carga
def _orden(rows):
    return sorted(rows, key=lambda r: (r["recorded_order"], r["cord_id"]))


def cargar_corpus(path=MEDIUM) -> list[Ficha]:
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    okr = {r["quipu_id"]: r["okr_ids"] for r in con.execute("SELECT quipu_id, okr_ids FROM quipu")}
    rows = con.execute(
        "SELECT cord_id, quipu_id, record_index, recorded_order, total_value, color_pattern,"
        " okr_group_id, group_spacing_cm FROM cord WHERE okr_level = 1 AND quipu_id <> 'QU1001'"
    ).fetchall()
    por_ficha: dict = {}
    for r in rows:
        por_ficha.setdefault((r["quipu_id"], r["record_index"]), []).append(r)
    fichas = []
    import json
    for (qid, ri), rs in sorted(por_ficha.items()):
        rs = _orden(rs)
        ids = json.loads(okr.get(qid) or "[]")
        esp = {}
        for r in rs:
            esp.setdefault(r["okr_group_id"], r["group_spacing_cm"])
        fichas.append(Ficha(qid, ri, ids[ri - 1] if ri - 1 < len(ids) else "?",
                            [r["total_value"] for r in rs],
                            [r["color_pattern"] or None for r in rs],
                            [r["okr_group_id"] for r in rs], esp))
    return fichas


def cargar_huanuco(path=HUANUCO) -> Ficha:
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    rs = _orden(con.execute(
        "SELECT cord_id, recorded_order, total_value, color_pattern FROM cord WHERE okr_level = 1"
    ).fetchall())
    g = con.execute("SELECT model_group, first_order, last_order, group_spacing_cm FROM model_group_spacing").fetchall()
    grupo_de = {}
    for x in g:
        for o in range(x["first_order"], x["last_order"] + 1):
            grupo_de[o] = x["model_group"]
    return Ficha("QU1001", 1, "-", [r["total_value"] for r in rs], [r["color_pattern"] for r in rs],
                 [grupo_de[r["recorded_order"]] for r in rs],
                 {x["model_group"]: x["group_spacing_cm"] for x in g})


# ---------------------------------------------------------------- utilidades
def sim(x, y):
    """Similitud de escala libre en [0,1]: min/max."""
    if x is None or y is None:
        return None
    if x == y:
        return 1.0
    if x <= 0 or y <= 0:
        return 0.0
    return min(x, y) / max(x, y)


def gmean(xs):
    if any(x <= 0 for x in xs):
        return 0.0
    return math.exp(sum(math.log(x) for x in xs) / len(xs))


def tramos_grupo(grupos):
    """Corridas contiguas de un mismo okr_group_id -> [(inicio, fin_exclusivo)]."""
    out, i = [], 0
    while i < len(grupos):
        j = i
        while j < len(grupos) and grupos[j] == grupos[i]:
            j += 1
        out.append((i, j))
        i = j
    return out


# ---------------------------------------------------------------- motivo principal
def motivo(valores, tramos):
    """Mejor encaje de [A][B](relleno)[c1][c2]. Devuelve (score, detalle) o (None, motivo_no_eval)."""
    n = len(valores)
    pre_s, pre_nul, pre_max = [0], [0], []
    for v in valores:
        pre_s.append(pre_s[-1] + (v or 0))
        pre_nul.append(pre_nul[-1] + (v is None))
    s = lambda a, b: pre_s[b] - pre_s[a]
    completo = lambda a, b: pre_nul[b] == pre_nul[a]

    conocidos = sorted(v for v in valores if v is not None)
    import bisect
    percentil = lambda x: bisect.bisect_right(conocidos, x) / len(conocidos)

    mejor, evaluable = None, False
    T = len(tramos)
    for i in range(T):
        for la in range(1, MAX_GRUPOS_BLOQUE + 1):
            if i + la >= T:
                break
            a0, a1 = tramos[i][0], tramos[i + la - 1][1]
            if a1 - a0 < 2 or not completo(a0, a1):
                continue
            A = s(a0, a1)
            if A <= 0:
                continue
            for lb in range(1, MAX_GRUPOS_BLOQUE + 1):
                if i + la + lb > T:
                    break
                b0, b1 = tramos[i + la][0], tramos[i + la + lb - 1][1]
                if b1 - b0 < 2 or not completo(b0, b1):
                    continue
                B = s(b0, b1)
                if B <= 0:
                    continue
                maxAB = max(valores[a0:b1])
                # sub-bloque de apertura: primer(os) grupo(s) de A vs de B
                sub = 0.5
                if la >= 2 and lb >= 2:
                    sub = max(sim(s(a0, tramos[i + ja][1]), s(b0, tramos[i + la + jb][1]))
                              for ja in range(la - 1) for jb in range(lb - 1))
                for k in range(b1, min(b1 + MAX_RELLENO + 1, n - 1)):
                    c1, c2 = valores[k], valores[k + 1]
                    if c1 is None or c2 is None:
                        continue
                    evaluable = True
                    if c1 <= 0 or c2 <= 0:
                        continue
                    comp = {
                        "cierre": sim(c1, c2),
                        "dominio": min(1.0, min(c1, c2) / maxAB) if maxAB > 0 else 0.0,
                        "proporcion": gmean([sim(c1 / A, 1 / 3), sim(c2 / B, 1 / 3)]),
                        "balance": sim(A + c1, B + c2),
                        "subbloque": sub,
                        # en QU1001 los cierres (500) son las cuerdas más grandes de TODA la ficha
                        "relevancia": percentil(min(c1, c2)),
                    }
                    sc = gmean(list(comp.values()))
                    if mejor is None or sc > mejor[0]:
                        mejor = (sc, {"A": (a0 + 1, a1, A), "B": (b0 + 1, b1, B),
                                      "c1": (k + 1, c1), "c2": (k + 2, c2), **comp})
    if mejor is None:
        return None, ("sin bloques completos con cierre evaluable" if not evaluable
                      else "cierres con valor 0")
    return mejor


# ---------------------------------------------------------------- rasgos secundarios
def rasgos(valores, colores, tramos):
    pares = [(a, b) for a, b in zip(valores, valores[1:]) if a is not None and b is not None]
    tasa_pares = (sum(a == b and a > 0 for a, b in pares) / len(pares)) if pares else None

    en_trio, n_col, i = 0, sum(c is not None for c in colores), 0
    while i < len(colores):
        j = i
        while j < len(colores) and colores[j] == colores[i]:
            j += 1
        if colores[i] is not None and j - i >= 3:
            en_trio += j - i
        i = j
    trios = en_trio / n_col if n_col else None

    jasp = None
    for k in range(len(valores) - 1):
        a, b = valores[k], valores[k + 1]
        if a is None or b is None:
            continue
        jasp = jasp or 0
        if a == b and a > 0 and any(":" in (colores[x] or "") for x in (k, k + 1)):
            jasp = 1
            break

    homs = []
    for a, b in tramos:
        cs = [c for c in colores[a:b] if c]
        if len(cs) >= 2:
            homs.append(max(cs.count(c) for c in set(cs)) / len(cs))
    hom = sum(homs) / len(homs) if homs else None
    return {"pares": tasa_pares, "trios": trios, "jaspeado": jasp, "grupos": hom}


# ---------------------------------------------------------------- puntaje total
def puntuar(valores, colores, grupos, ref_rasgos):
    tramos = tramos_grupo(grupos)
    out = {"n_cuerdas": len(valores),
           "cobertura_valor": sum(v is not None for v in valores) / len(valores) if valores else 0}
    if len(valores) < MIN_CUERDAS:
        out.update(score=None, motivo=None, no_evaluable=f"menos de {MIN_CUERDAS} cuerdas")
        return out
    m = motivo(valores, tramos)
    r = rasgos(valores, colores, tramos)
    sims = {}
    for k, v in r.items():
        if k == "jaspeado":
            sims[k] = v
        else:
            sims[k] = sim(v, ref_rasgos[k]) if v is not None else None
    disp = [x for x in sims.values() if x is not None]
    sec = sum(disp) / len(disp) if disp else None
    out.update({f"r_{k}": v for k, v in r.items()})
    out.update({f"s_{k}": v for k, v in sims.items()})
    out["secundario"] = sec
    if m[0] is None:
        out.update(score=None, motivo=None, no_evaluable=m[1])
        return out
    out["motivo"] = m[0]
    out["detalle"] = m[1]
    out["score"] = PESO_MOTIVO * m[0] + (1 - PESO_MOTIVO) * (sec if sec is not None else 0)
    out["no_evaluable"] = None
    return out
