"""try-1-m: filtro estructural "6 unidades locales" (generalización de try-6).

Busca en cada ficha del corpus una zona de 6 unidades locales seguidas, como las 6
categorías locales de Huánuco (extractores, tejedores, pastores, productores, cazadores,
artesanos). Cada variante es una forma documentada de marcar esas 6 unidades:

  V1  2 + 4    dos grupos seguidos: el 1.º forma 2 tramos de color y el 2.º forma 4
               (QU1001, G3+G4; método de try-6).
  V2  ESPACIO  6 grupos seguidos, delimitados por huecos MAYORES que los internos
               (Alejo: "si tengo un quipu solo de servicios locales, haría seis grupos";
               "el criterio general sería el espaciado").
  V3  ALTERNA  6 tramos de color que alternan exactamente 2 colores (A B A B A B) dentro
               de 1 o 2 grupos (Alejo: "dos colores para seis categorías … dos series de tres").
  V4  SERIE    6 subunidades seguidas con la misma SERIACIÓN de colores (un ciclo de 3 a 5
               colores que se repite, p. ej. W MB GG GG:W …), como UR63 = QU0287 de Puruchuco
               (Urton y Brezine 2007, pp. 366, 373).

Reglas comunes (ver README.md para las citas):
  - unidad = ficha (quipu_id, record_index); cuerdas de nivel 1 en recorded_order.
  - grupos = tramos contiguos de okr_group_id; tramos = cambios de color dentro del grupo.
  - una cuerda sin color no es un color: la zona que la contiene no se evalúa en V1/V3/V4.
  - intrusas: grupos de 1 cuerda pueden saltarse (máx. 3) en V2 y V4, como las cuerdas
    sueltas 10/20/68/80/40 del documento de 1549; en V4 un grupo de <= 3 cuerdas que continúa
    la serie se une al anterior (UR63: 15 + 3 = una subunidad).
  - duplicado: si la misma firma aparece 2+ veces en la ficha se MARCA (puede ser tabla o
    copia de control, Urton y Brezine 2007 pp. 358-359); no se descarta.
  - sin barajado: es un filtro determinista. Validación por controles positivos.

Uso (desde la raíz del repo):  python try-1-m/filtro.py
"""
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "data"
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

MAX_INTRUSAS = 3
CONTROLES = {"QU1001": "Huánuco (modelo)", "QU0287": "Puruchuco UR63, nivel I (6 subunidades)",
             "QU0297": "Puruchuco UR73, gemelo roto de UR63"}

SQL = """SELECT quipu_id, record_index, recorded_order, total_value, color_pattern,
                okr_group_id, group_spacing_cm
         FROM cord WHERE okr_level = 1 ORDER BY quipu_id, record_index, recorded_order"""


# ------------------------------------------------------------------ utilidades
def grupos(gid):
    b, s = [], 0
    for i in range(1, len(gid) + 1):
        if i == len(gid) or gid[i] != gid[s]:
            b.append((s, i))
            s = i
    return b


def tramos(c, a, e):
    out, s = [], a
    for i in range(a + 1, e + 1):
        if i == e or c[i] != c[s]:
            out.append((s, i))
            s = i
    return out


def con_color(c, a, e):
    return all(c[i] for i in range(a, e))


def fmt(v, a, e):
    return " ".join("?" if np.isnan(x) else str(int(x)) for x in v[a:e])


# ------------------------------------------------------------------ variantes
def v1_dos_cuatro(v, c, b, sp):
    out = []
    for j in range(len(b) - 1):
        t1, t2 = tramos(c, *b[j]), tramos(c, *b[j + 1])
        if len(t1) == 2 and len(t2) == 4 and con_color(c, b[j][0], b[j + 1][1]):
            out.append({"grupos": [j, j + 1], "partes": t1 + t2, "intrusas": 0,
                        "firma": tuple(e - s for s, e in t1 + t2)})
    return out


def v2_espacio(v, c, b, sp):
    """6 grupos seguidos (saltando hasta 3 grupos de 1 cuerda) cuyos huecos externos
    son mayores que todos los huecos internos. sp[j] = hueco después del grupo j."""
    out = []
    n = len(b)
    for j in range(n):
        idx, k, intr = [], j, 0
        while k < n and len(idx) < 6:
            if b[k][1] - b[k][0] == 1 and idx and intr < MAX_INTRUSAS and k + 1 < n:
                intr += 1
            else:
                idx.append(k)
            k += 1
        if len(idx) < 6:
            break
        if b[idx[0]][1] - b[idx[0]][0] == 1:            # la zona no empieza con una intrusa
            continue
        if intr and any(b[m][1] - b[m][0] == 1 for m in idx):
            continue                                     # si se saltan sueltas, ningún bloque puede ser suelto
        internos = [sp[m] for m in range(idx[0], idx[-1])]
        antes = sp[j - 1] if j > 0 else np.inf
        despues = sp[idx[-1]] if idx[-1] < n - 1 else np.inf
        if any(np.isnan(x) for x in internos) or np.isnan(antes) or np.isnan(despues):
            continue
        if min(antes, despues) > max(internos) and not (np.isinf(antes) and np.isinf(despues)):
            out.append({"grupos": idx, "partes": [b[m] for m in idx], "intrusas": intr,
                        "firma": tuple(b[m][1] - b[m][0] for m in idx)})
    return out


def v3_alterna(v, c, b, sp):
    out = []
    for k in (1, 2):
        for j in range(len(b) - k + 1):
            a, e = b[j][0], b[j + k - 1][1]
            T = [t for g in b[j:j + k] for t in tramos(c, *g)]
            if len(T) != 6 or not con_color(c, a, e):
                continue
            cols = [c[s] for s, _ in T]
            A, B = cols[0], cols[1]
            if A != B and all(cols[i] == (A if i % 2 == 0 else B) for i in range(6)):
                out.append({"grupos": list(range(j, j + k)), "partes": T, "intrusas": 0,
                            "firma": tuple(e2 - s for s, e2 in T)})
    return out


def serie(c, a, e):
    """(ancla, periodo) si el grupo es una seriación: el color ancla reaparece cada p cuerdas
    (p = 3..5) al menos 2 veces y cada ciclo empieza con el ancla. None si no."""
    n = e - a
    if not con_color(c, a, e):
        return None
    ancla = c[a]
    for p in (3, 4, 5):
        pos = [i for i in range(a, e) if c[i] == ancla]
        if pos == list(range(a, e, p)) and (n >= 2 * p or n <= p):
            return ancla, p
    return None


def v4_serie(v, c, b, sp):
    # 1) etiquetar grupos; unir al anterior los grupos cortos (<= 3) que continúan la serie
    unid, intr = [], 0
    for j, (a, e) in enumerate(b):
        s = serie(c, a, e)
        if unid and s and unid[-1]["serie"] and s[0] == unid[-1]["serie"][0] and e - a <= 3:
            unid[-1]["fin"] = e
            unid[-1]["grupos"].append(j)
            continue
        unid.append({"ini": a, "fin": e, "serie": s, "grupos": [j]})
    # 2) tramos MÁXIMOS de subunidades seriadas con el mismo ancla; se acepta si son
    #    exactamente 6 (las 6 categorías; una serie más larga es otra organización)
    ok = lambda u, a: u["serie"] and u["serie"][0] == a and u["fin"] - u["ini"] > 3
    out, i = [], 0
    while i < len(unid):
        if not unid[i]["serie"] or unid[i]["fin"] - unid[i]["ini"] <= 3:
            i += 1
            continue
        a, k = unid[i]["serie"][0], i
        while k < len(unid) and ok(unid[k], a):
            k += 1
        run = unid[i:k]
        if len(run) == 6:
            out.append({"grupos": [g for u in run for g in u["grupos"]],
                        "partes": [(u["ini"], u["fin"]) for u in run],
                        "intrusas": sum(len(u["grupos"]) - 1 for u in run),
                        "firma": ("serie", a) + tuple(u["fin"] - u["ini"] for u in run)})
        i = max(k, i + 1)
    return out


VARIANTES = {"V1_2+4": v1_dos_cuatro, "V2_espacio": v2_espacio,
             "V3_alterna": v3_alterna, "V4_serie": v4_serie}


# ------------------------------------------------------------------ dibujo
def diagrama(titulo, v, c, b, h):
    partes = h["partes"]
    corte_grupo = {b[g][0] for g in h["grupos"][1:]}
    filas, cortes = ["", "", ""], []
    for ti, (s, e) in enumerate(partes):
        for i in range(s, e):
            celdas = (str(i + 1), "?" if np.isnan(v[i]) else str(int(v[i])), c[i] or "-")
            w = max(map(len, celdas))
            if filas[0]:
                sep = " ┊ " if i in corte_grupo else (" | " if i == s else " ")
                if i == s and i != partes[ti - 1][1]:
                    sep = " ┊…┊ "                          # salto (intrusas en medio)
                filas = [f + sep for f in filas]
                if i == s:
                    cortes.append(len(filas[0]))
            filas = [f + x.rjust(w + 1) for f, x in zip(filas, celdas)]
    ini, fin, llaves = [0] + cortes, cortes + [len(filas[0])], ""
    for ti, (s, e) in enumerate(zip(ini, fin)):
        w = e - s - (3 if ti < len(ini) - 1 else 0)
        lab = f"U{ti + 1}"
        llaves += (("└" + lab.center(w - 2, "─") + "┘") if w >= 4 else lab.rjust(w)).ljust(e - s)
    return "\n".join([titulo, "cuerda:" + filas[0], "valor :" + filas[1], "color :" + filas[2],
                      "        " + llaves, ""])


# ------------------------------------------------------------------ main
def ficha_huanuco():
    h = pd.read_sql(SQL, sqlite3.connect(DATA / "huanuco/quipus.sqlite"))
    sp = pd.read_csv(DATA / "huanuco/model_group_spacing.csv", encoding="utf-8-sig")
    b = [(int(a) - 1, int(z)) for a, z in zip(sp.first_order, sp.last_order)]
    return (h.total_value.to_numpy(float), h.color_pattern.fillna("").to_numpy(), b,
            sp.group_spacing_cm.to_numpy(float))


def evaluar(q, ri, v, c, b, sp, filas, dib):
    for nombre, fn in VARIANTES.items():
        hs = fn(v, c, b, sp)
        firmas = [h["firma"] for h in hs]
        for h in hs:
            veces = firmas.count(h["firma"])
            a0, e0 = h["partes"][0][0], h["partes"][-1][1]
            filas.append({
                "quipu_id": q, "record_index": ri, "variante": nombre,
                "n_cuerdas": len(v), "cuerda_ini": a0 + 1, "cuerda_fin": e0,
                "grupos": "+".join(f"G{g + 1}" for g in h["grupos"]),
                "tamaños": "-".join(str(e - s) for s, e in h["partes"]),
                "valores": " | ".join(fmt(v, s, e) for s, e in h["partes"]),
                "faltantes": int(sum(np.isnan(v[s:e]).sum() for s, e in h["partes"])),
                "intrusas": h["intrusas"], "veces_en_ficha": veces, "duplicado": veces > 1,
                "tamaños_iguales": len({e - s for s, e in h["partes"]}) == 1,
            })
            if q in CONTROLES or veces == 1:
                dib.append(diagrama(f"### {q} [{nombre}] {filas[-1]['grupos']}"
                                    + ("  (duplicado)" if veces > 1 else ""), v, c, b, h))


def main():
    filas, dib = [], []
    hv, hc, hb, hsp = ficha_huanuco()
    evaluar("QU1001", 1, hv, hc, hb, hsp, filas, dib)

    corpus = pd.read_sql(SQL, sqlite3.connect(DATA / "medium/quipus.sqlite"))
    corpus = corpus[corpus.quipu_id != "QU1001"]
    n_fichas = 0
    for (q, ri), g in corpus.groupby(["quipu_id", "record_index"], sort=False):
        n_fichas += 1
        v, c = g.total_value.to_numpy(float), g.color_pattern.fillna("").to_numpy()
        b = grupos(g.okr_group_id.fillna(-1).to_numpy())
        sp = g.groupby(g.okr_group_id.fillna(-1), sort=False).group_spacing_cm.first().to_numpy(float)
        if len(sp) != len(b):                       # okr_group_id repetido no contiguo
            sp = np.array([g.group_spacing_cm.iloc[a] for a, _ in b], float)
        evaluar(q, ri, v, c, b, sp, filas, dib)

    R = pd.DataFrame(filas)
    R.to_csv(OUT / "hallazgos.csv", index=False)
    (OUT / "diagramas.txt").write_text("\n".join(dib), encoding="utf-8")

    C = R[R.quipu_id != "QU1001"]
    res = []
    for nombre in VARIANTES:
        x = C[C.variante == nombre]
        u = x[~x.duplicado]
        res.append({"variante": nombre, "fichas_con_hallazgo": x.quipu_id.nunique(),
                    "fichas_sin_duplicado": u.quipu_id.nunique(),
                    "fichas_sin_duplicado_ni_faltantes": u[u.faltantes == 0].quipu_id.nunique(),
                    **{f"control_{k}": bool(((R.quipu_id == k) & (R.variante == nombre)).any())
                       for k in CONTROLES}})
    todas = C[~C.duplicado]
    res.append({"variante": "CUALQUIERA", "fichas_con_hallazgo": C.quipu_id.nunique(),
                "fichas_sin_duplicado": todas.quipu_id.nunique(),
                "fichas_sin_duplicado_ni_faltantes": todas[todas.faltantes == 0].quipu_id.nunique(),
                **{f"control_{k}": bool((R.quipu_id == k).any()) for k in CONTROLES}})
    S = pd.DataFrame(res)
    S.to_csv(OUT / "resumen.csv", index=False)
    print(f"Fichas del corpus: {n_fichas}")
    print(S.to_string(index=False))


if __name__ == "__main__":
    main()
