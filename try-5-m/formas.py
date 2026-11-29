"""Formas C y D sobre las zonas de seis unidades de Open Quipu (ver SPEC.md)."""
import argparse
import csv
import math
import os
import sys
from functools import cache
from itertools import combinations_with_replacement, permutations
from tempfile import TemporaryDirectory
from time import perf_counter

sys.dont_write_bytecode = True

import numpy as np
from scipy.special import gammainccinv

import comun

PRUEBAS = ("comp", "color", "esp", "orden")
CONTROL = {
    "QU0287": "UR063: seis unidades publicadas",
    "QU0297": "UR073: fragmento de un duplicado de UR063",
    "QU0288": "UR064: Puruchuco, nivel II",
    "QU0292": "UR068: Puruchuco, nivel II",
    "QU0290": "UR066: Puruchuco, nivel III",
    "QU0291": "UR067: Puruchuco, nivel III",
    "QU0131": "AS120/UR1120: suma interna publicada",
    "QU0067": "AS057/UR1057: formato proporcional 1:2 publicado",
}
REF = ("QU1001", 1)
SUM_REF = ((360, 440, 240, 180, 40, 120), (180, 440, 240, 180, 40, 120))
PERM = np.array(list(permutations(range(6))))
N_PERM = len(PERM)
P_CRITERIO, P_ZONA, Q_FICHA = 0.05, 0.01, 0.10
MIN_PRUEBAS_D = 3
LIMITES_BH = 10, 1e-7
# Posiciones de UR068 A+B+C frente a los duplicados de nivel III (lecturas.md §3).
COTEJO_CERO = (("QU0290", 15, (16, 36, 56)), ("QU0290", 24, (25, 45, 65)),
               ("QU0290", 31, (32, 52, 72)), ("QU0291", 28, (29, 49, 69)))


def ficha_id(f):
    return f["quipu_id"], f["record_index"]


def leer_csv(ruta):
    with ruta.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def escribir_csv(ruta, filas):
    filas = [{k: ("" if isinstance(v, float) and math.isnan(v) else v)
              for k, v in fila.items() if not k.startswith("_")} for fila in filas]
    campos = list(dict.fromkeys(k for fila in filas for k in fila))
    with ruta.open("w", encoding="utf-8-sig", newline="") as handle:
        escritor = csv.DictWriter(handle, campos)
        escritor.writeheader()
        escritor.writerows(filas)


def similitud_permutada(valores, referencias):
    """Devuelve el numerador entero de la distancia L1 mínima y su denominador."""
    perm = np.asarray(valores, dtype=np.int64)[PERM]
    total = perm[0].sum()
    escala = math.lcm(*(sum(ref) for ref in referencias))
    distancias = [np.abs(perm * sum(ref) - np.asarray(ref) * total).sum(axis=1)
                  * (escala // sum(ref)) for ref in referencias]
    return np.minimum.reduce(distancias), 2 * escala * total


def colas_enumeradas(distancia):
    """Distancia menor = más similitud. Las colas se conservan como conteos enteros."""
    _, inversa, masa = np.unique(distancia, return_inverse=True, return_counts=True)
    cola = masa.cumsum()
    return cola[inversa], (2 * cola - masa)[inversa]


def prueba_orden(f, partes):
    """Nulo exacto sobre las 720 permutaciones conjuntas de las seis unidades."""
    tam = tuple(e - s for s, e in partes)
    sumas = tuple(float(f["v"][s:e].sum()) for s, e in partes)
    d_tam, _ = similitud_permutada(tam, tuple(comun.TAM_REF.values()))
    p, mp = colas_enumeradas(d_tam)
    out = {"orden_p_tam": p[0] / N_PERM, "orden_midp_tam": mp[0] / (2 * N_PERM),
           "orden_pmin_tam": p.min() / N_PERM, "orden_p_sum": np.nan,
           "orden_midp_sum": np.nan, "orden_pmin_sum": np.nan, "orden_sim_sum": np.nan}
    if all(math.isfinite(x) and x > 0 for x in sumas):
        d_sum, escala = similitud_permutada(sumas, SUM_REF)
        p_sum, mp_sum = colas_enumeradas(d_sum)
        out.update(orden_p_sum=p_sum[0] / N_PERM, orden_midp_sum=mp_sum[0] / (2 * N_PERM),
                   orden_pmin_sum=p_sum.min() / N_PERM, orden_sim_sum=1 - d_sum[0] / escala)
        p = np.minimum(N_PERM, 2 * np.minimum(p, p_sum))
        mp = np.minimum(2 * N_PERM, 2 * np.minimum(mp, mp_sum))
    soporte, masa = np.unique(np.column_stack((p, mp)), axis=0, return_counts=True)
    return {**out, "sumas_unidades": representar(sumas),
            "orden_p": p[0] / N_PERM, "orden_midp": mp[0] / (2 * N_PERM),
            "orden_pmin": p.min() / N_PERM,
            "_orden_nulo": (masa / N_PERM, soporte[:, 0] / N_PERM, soporte[:, 1] / (2 * N_PERM))}


def representar(valores):
    return " ".join("?" if np.isnan(x) else str(int(x)) for x in valores)


def evaluar_zonas(f):
    zonas = comun.zonas(f)
    if not zonas:
        return []
    unidad = comun.prueba_unidad(f["v"])
    filas = []
    for i, zona in enumerate(zonas, 1):
        partes = zona["partes"]
        a, e = partes[0][0], partes[-1][1]
        valores = [f["v"][s:t] for s, t in partes]
        forma, referencia = comun.forma(partes)
        filas.append({
            "quipu_id": f["quipu_id"], "record_index": f["record_index"], "zona": i,
            "referencia": ficha_id(f) == REF, "control": f["quipu_id"] in CONTROL,
            "region": f["region"], "procedencia": f["provenance"], "alias": f["alias"],
            "variantes": " · ".join(zona["variantes"]),
            "grupos": "+".join(f"G{j + 1}" for j in zona["grupos"]),
            "cuerdas": f"{f['orden'][a]}-{f['orden'][e - 1]}",
            "posiciones_ficha": f"{a + 1}-{e}", "n_cuerdas_ficha": len(f["v"]),
            "n_cuerdas_zona": sum(map(len, valores)),
            "tamaños": "-".join(str(len(v)) for v in valores),
            "tamaños_iguales": len(set(map(len, valores))) == 1, "duplicado": zona["duplicado"],
            "intrusas": zona["intrusas"], "faltantes": sum(int(np.isnan(v).sum()) for v in valores),
            "valores": " · ".join(representar(v) for v in valores),
            "forma": forma, "forma_ref": referencia, **unidad,
            **comun.prueba_composicion(f, partes),
            **comun.prueba_color(f, partes, f["b"]),
            **comun.prueba_espacio(f, partes), **prueba_orden(f, partes),
            "_partes": partes,
        })
    return filas


def comprobar_variantes(zonas):
    """Contrasta hallazgos estructurales por ficha con la salida versionada de try-1-m."""
    ruta = comun.REPO / "try-1-m" / "out" / "hallazgos.csv"
    anterior = {(ficha_id({**z, "record_index": int(z["record_index"])}), z["variante"],
                 f"{z['cuerda_ini']}-{z['cuerda_fin']}", z["tamaños"], z["duplicado"] == "True")
                for z in leer_csv(ruta)}
    actual = {(ficha_id(z), variante, z["posiciones_ficha"], z["tamaños"], z["duplicado"])
              for z in zonas for variante in z["variantes"].split(" · ")}
    if actual != anterior:
        raise RuntimeError(f"Las variantes difieren de try-1-m en {len(actual ^ anterior)} hallazgos")


def frentes(objetivos):
    """Capas de dominancia estricta. Los empates comparten frente."""
    a, b = objetivos[:, None, :], objetivos[None, :, :]
    domina = (a >= b).all(axis=2) & (a > b).any(axis=2)
    dominadores = domina.sum(axis=0)
    frente = np.zeros(len(objetivos), dtype=int)
    nivel = 0
    while (libres := dominadores == 0).any():
        nivel += 1
        frente[libres] = nivel
        dominadores -= domina[libres].sum(axis=0)
        dominadores[libres] = -1
    return frente


def ranking_c(zonas, pruebas, con_forma):
    filas = [z.copy() for z in zonas]
    evidencia = np.array([[z[p + "_midp"] for p in pruebas] for z in zonas])
    evidencia = np.where(np.isnan(evidencia), -np.inf, -np.log10(np.maximum(evidencia, 1e-300)))
    objetivos = np.column_stack(([z["forma"] for z in zonas], evidencia)) if con_forma else evidencia
    for z, frente, evaluados, suma in zip(
            filas, frentes(objetivos), np.isfinite(objetivos).sum(axis=1),
            np.where(np.isfinite(evidencia), evidencia, 0).sum(axis=1)):
        z.update(frente_C=int(frente), n_criterios_evaluados=int(evaluados), evidencia_C=float(suma))
    filas.sort(key=lambda z: (z["frente_C"], -z["n_criterios_evaluados"], -z["evidencia_C"],
                              ficha_id(z), z["zona"]))
    mejores = {}
    for z in filas:
        mejores.setdefault(ficha_id(z), z)
    ranking = [z for z in mejores.values() if ficha_id(z) != REF]
    return filas, ranking


def evidencia_nula(nulos):
    """Producto de los soportes exactos de hasta dos pruebas en escala de Fisher."""
    soporte, masa = np.array([0.0]), np.array([1.0])
    for probs, _, mid in nulos:
        h = -np.log(np.maximum(mid, 1e-300))
        soporte = (soporte[:, None] + h).ravel()
        masa = (masa[:, None] * probs).ravel()
    return soporte, masa


def nulo_fisher(nulos, umbrales):
    """CDF de Fisher con mid-p discretos. Independencia entre pruebas como modelo de trabajo."""
    k = len(nulos)
    if k < MIN_PRUEBAS_D:
        return np.zeros_like(umbrales)
    a, pa = evidencia_nula(nulos[:2])
    b, pb = evidencia_nula(nulos[2:])
    indices = np.argsort(b)
    cola = np.r_[np.cumsum(pb[indices][::-1])[::-1], 0.0]
    criticos = gammainccinv(k, umbrales)
    limites = np.nextafter(criticos[:, None] - a, -np.inf)
    return np.clip(cola[np.searchsorted(b[indices], limites)] @ pa, 0, 1)


def corregir(fichas, p_col):
    """Bonferroni por todas las zonas detectadas y BH entre las fichas evaluables."""
    ajustadas = {}
    for key, zonas in fichas.items():
        evaluables = [z for z in zonas if np.isfinite(z[p_col])]
        if evaluables:
            mejor = min(evaluables, key=lambda z: (z[p_col], z["zona"]))
            ajustadas[key] = (mejor, min(1.0, mejor[p_col] * len(zonas)))
    qs = comun.bh([x[1] for x in ajustadas.values()])
    return {key: (*x, float(q)) for (key, x), q in zip(ajustadas.items(), qs)}


def calcular_d(fichas, pruebas):
    for zonas in fichas.values():
        for z in zonas:
            nulos = tuple(z["_" + p + "_nulo"] for p in pruebas if "_" + p + "_nulo" in z)
            ps = [z[p + "_midp"] for p in pruebas if "_" + p + "_nulo" in z]
            z["n_pruebas_D"] = len(ps)
            z["_nulos_D"] = nulos
            if len(ps) >= MIN_PRUEBAS_D:
                z["p_D"] = comun.fisher(ps)
                z["pmin_D"] = comun.fisher([float(nulo[2].min()) for nulo in nulos])
                z["p_D_stouffer"] = comun.stouffer(ps)[1]
            else:
                z["p_D"] = z["pmin_D"] = z["p_D_stouffer"] = np.nan
    corpus = {k: v for k, v in fichas.items() if k != REF}
    resultados = {}
    for sufijo in ("", "_stouffer"):
        p_col = "p_D" + sufijo
        calibracion = corregir(fichas, p_col)
        ajuste = corregir(corpus, p_col)
        for key, zonas in fichas.items():
            _, p, q = ajuste.get(key, (None, np.nan, np.nan))
            _, p_cal, q_cal = calibracion.get(key, (None, np.nan, np.nan))
            for z in zonas:
                z.update({f"p_ficha_D{sufijo}": p if key != REF else p_cal,
                          f"q_D{sufijo}": q if key != REF else q_cal,
                          f"q_D_calibrado{sufijo}": q_cal, "n_zonas_ficha": len(zonas),
                          "n_zonas_evaluables_D": sum(np.isfinite(w[p_col]) for w in zonas)})
        resultados[sufijo] = sorted((x[0] for x in ajuste.values()),
                                     key=lambda z: (z[f"p_ficha_D{sufijo}"], z[p_col], ficha_id(z)))
    return resultados


def cola_poisson_binomial(probs, observado):
    """Cola superior exacta para indicadores independientes de probabilidades distintas."""
    if observado == 0:
        return 1.0
    masa = np.array([1.0])
    for p in probs:
        masa = np.r_[masa * (1 - p), 0.0] + np.r_[0.0, masa * p]
    return min(1.0, float(masa[observado:].sum()))


@cache
def estados_bh(k):
    """Estados de las k primeras posiciones, expresadas en intervalos de los k umbrales BH."""
    estados = np.array(list(combinations_with_replacement(range(k + 1), k)))
    combinaciones = np.array([[math.comb(x + i, i + 1) for x in range(k + 1)]
                              for i in range(k)])
    indice = lambda t: combinaciones[np.arange(k), t].sum(axis=1)
    inverso = np.argsort(indice(estados))
    transiciones = [inverso[indice(np.sort(np.column_stack((estados, np.full(len(estados), i))),
                                          axis=1)[:, :k])] for i in range(k)]
    rangos = np.arange(1, k + 1)
    rechazos = np.max(np.where(estados < rangos, rangos, 0), axis=1)
    return rechazos, transiciones


def nulo_bh(cdf, observado):
    """Distribución BH hasta k rangos, con cota explícita para cruces de rango > k.

    En cada estado se guardan los k menores intervalos de p ordenados. Ignorar cruces
    superiores solo puede reducir los rechazos. Para rango j, un cruce requiere
    al menos j fichas bajo el umbral j, cuya probabilidad es Poisson-binomial.
    """
    n = len(cdf)
    if n == 0:
        return 0.0, 1.0, 0.0, 0.0, 0
    max_k, tolerancia = LIMITES_BH
    colas = np.array([cola_poisson_binomial(cdf[:, j - 1], j) for j in range(1, n + 1)])
    for k in range(1, min(max_k, n) + 1):
        error_e = float(colas[k:] @ np.arange(k + 1, n + 1))
        if error_e <= tolerancia:
            break
    rechazos, transiciones = estados_bh(k)
    masa = np.zeros(len(rechazos))
    masa[-1] = 1.0
    for probs in np.diff(np.column_stack((np.zeros(n), cdf[:, :k], np.ones(n))), axis=1):
        nueva = masa * probs[-1]
        for prob, destinos in zip(probs[:-1], transiciones):
            if prob > 0:
                nueva += np.bincount(destinos, weights=masa * prob, minlength=len(masa))
        masa = nueva
    error_p = 0.0 if observado == 0 else min(1.0, float(colas[max(k, observado - 1):].sum()))
    p_global = 1.0 if observado == 0 else min(1.0, float(masa[rechazos >= observado].sum()))
    return float(masa @ rechazos), p_global, error_e, error_p, k


def cifras_azar(fichas, panel, pruebas):
    filas = []
    zonas = [z for zz in fichas.values() for z in zz]
    for prueba in pruebas:
        evaluadas = [z for z in zonas if "_" + prueba + "_nulo" in z]
        probs = [float(masa[p <= P_CRITERIO + 1e-15].sum())
                 for z in evaluadas for masa, p, _ in [z["_" + prueba + "_nulo"]]]
        obs = sum(z[prueba + "_p"] <= P_CRITERIO + 1e-15 for z in evaluadas)
        filas.append({"panel": panel, "criterio": prueba, "unidad": "zona", "umbral": P_CRITERIO,
                      "evaluables": len(evaluadas), "no_evaluables": len(zonas) - len(evaluadas),
                      "observados": obs, "esperados": sum(probs),
                      "p_global": cola_poisson_binomial(probs, obs), "modelo": "Poisson-binomial"})
    ajuste = corregir(fichas, "p_D")
    umbrales = Q_FICHA * np.arange(1, len(ajuste) + 1) / max(1, len(ajuste))
    cdf, probs = [], []
    for key in ajuste:
        zz = fichas[key]
        evaluables = [z for z in zz if np.isfinite(z["p_D"])]
        cdfs = np.array([nulo_fisher(z["_nulos_D"], np.r_[P_ZONA, umbrales / len(zz)])
                         for z in evaluables])
        probs.extend(cdfs[:, 0])
        cdf.append(1 - np.prod(1 - cdfs[:, 1:], axis=0))
    obs = sum(z["p_D"] <= P_ZONA for z in zonas)
    filas.append({"panel": panel, "criterio": "p_D", "unidad": "zona", "umbral": P_ZONA,
                  "evaluables": len(probs), "no_evaluables": len(zonas) - len(probs),
                  "observados": obs, "esperados": float(sum(probs)),
                  "p_global": cola_poisson_binomial(probs, obs),
                  "modelo": "Fisher discreto + Poisson-binomial"})
    obs = sum(q <= Q_FICHA for _, _, q in ajuste.values())
    esperado, p, error_e, error_p, k = nulo_bh(np.array(cdf), obs)
    filas.append({"panel": panel, "criterio": "q_D", "unidad": "ficha", "umbral": Q_FICHA,
                  "evaluables": len(ajuste), "no_evaluables": len(fichas) - len(ajuste),
                  "observados": obs, "esperados": esperado, "p_global": p,
                  "error_max_esperados": error_e, "error_max_p_global": error_p, "rangos_BH": k,
                  "modelo": "Fisher discreto + Bonferroni + BH conjunto"})
    return filas


def correr(fichas, zonas, pruebas=PRUEBAS, con_forma=True):
    zonas, ranking_corpus = ranking_c(zonas, pruebas, con_forma)
    por_ficha = {ficha_id(f): [] for f in fichas}
    for z in zonas:
        por_ficha[ficha_id(z)].append(z)
    d = calcular_d(por_ficha, pruebas)
    ranking_corpus = [dict(z, puesto=i) for i, z in enumerate(ranking_corpus, 1)]
    d = {k: [dict(z, puesto=i) for i, z in enumerate(r, 1)] for k, r in d.items()}
    return {"zonas": zonas, "fichas": por_ficha, "C": ranking_corpus, "D": d[""],
            "Stouffer": d["_stouffer"], "ref": next(z for z in zonas if ficha_id(z) == REF)}


def lista(ranking, n):
    return " ".join(f"{q}/{ri}" for q, ri in map(ficha_id, ranking[:n]))


def finales(resultado, forma):
    if forma == "C":
        return [z for z in resultado["C"] if z["frente_C"] == 1]
    return [z for z in resultado["D"] if z["q_D"] <= Q_FICHA]


def sensibilidad(salidas, fichas_entrada):
    filas = []
    ceros = {p: sum(int((f["v"] == 0).sum()) for f in fichas if ficha_id(f) != REF)
             for p, fichas in fichas_entrada.items()}
    for (politica, variante), r in salidas.items():
        zonas = [z for z in r["zonas"] if not z["referencia"]]
        ref = r["ref"]
        c1 = finales(r, "C")
        filas.append({"politica": politica, "variante": variante, "zonas_corpus": len(zonas),
                      "ceros_nivel_1_corpus": ceros[politica],
                      "fichas_con_zona": len(r["C"]), "zonas_evaluables_D": sum(
                          np.isfinite(z["p_D"]) for z in zonas),
                      "fichas_evaluables_D": len(r["D"]), "fichas_q_D_hasta_0_10": len(finales(r, "D")),
                      "zonas_con_faltantes": sum(z["faltantes"] > 0 for z in zonas),
                      "zonas_evaluables_orden_sum": sum(np.isfinite(z["orden_p_sum"]) for z in zonas),
                      "zonas_frente_1": sum(z["frente_C"] == 1 for z in zonas),
                      "frente_1_fichas": lista(c1, len(c1)),
                      "frente_C_QU1001": ref["frente_C"], "p_D_QU1001": ref["p_D"],
                      "q_D_QU1001_calibrado": ref["q_D"], "top_5_C": lista(r["C"], 5),
                      "top_10_C": lista(r["C"], 10), "top_5_D": lista(r["D"], 5),
                      "top_10_D": lista(r["D"], 10), "top_10_Stouffer": lista(r["Stouffer"], 10),
                      "n_q_Stouffer_hasta_0_10": sum(z["q_D_stouffer"] <= Q_FICHA for z in r["Stouffer"]),
                      **{"zonas_evaluables_" + p: sum("_" + p + "_nulo" in z for z in zonas)
                         for p in PRUEBAS}})
    return filas


def controles(salidas, fichas_entrada):
    filas = []
    for politica, fichas in fichas_entrada.items():
        r = salidas[politica, "completa"]
        ranking_c = {ficha_id(z): z for z in r["C"]}
        ranking_d = {ficha_id(z): z for z in r["D"]}
        control_sub = {k: zz for k, zz in r["fichas"].items() if k[0] in CONTROL}
        ajustado_sub = corregir(control_sub, "p_D")
        valores = {f["quipu_id"]: dict(zip(f["orden"], f["v"])) for f in fichas if f["record_index"] == 1
                   and f["quipu_id"] in {"QU0290", "QU0291", "QU0292"}}
        cotejo = {}
        for objetivo, pos, partes in COTEJO_CERO:
            partes_v = [valores["QU0292"][p] for p in partes]
            v = valores[objetivo][pos]
            cotejo.setdefault(objetivo, []).append(
                f"UR068 {'+'.join(map(str, partes))}: {representar(partes_v).replace(' ', '+')} "
                f"→ {objetivo} #{pos}: {representar([v])}")
        for f in fichas:
            key = ficha_id(f)
            q = key[0]
            if q not in CONTROL and key != REF:
                continue
            zonas = r["fichas"][key]
            c = r["ref"] if key == REF else ranking_c.get(key, {})
            d = r["ref"] if key == REF else ranking_d.get(key, {})
            filas.append({
                "politica": politica, "quipu_id": q, "record_index": key[1],
                "referencia": key == REF, "control": q in CONTROL,
                "motivo": CONTROL.get(q, "Huánuco G1–G4, referencia de construcción"),
                "n_cuerdas": len(f["v"]), "nulos_ficha": int(np.isnan(f["v"]).sum()),
                "ceros_ficha": int((f["v"] == 0).sum()), "zonas": len(zonas),
                "variantes": " · ".join(dict.fromkeys(v for z in zonas for v in z["variantes"].split(" · "))),
                "zonas_evaluables_D": sum(np.isfinite(z["p_D"]) for z in zonas),
                "zona_C": c.get("cuerdas"), "frente_C": c.get("frente_C"), "puesto_C": c.get("puesto"),
                "zona_D": d.get("cuerdas") if np.isfinite(d.get("p_D", np.nan)) else "",
                "puesto_D": d.get("puesto"),
                "p_D": d.get("p_D"), "p_ficha_D": d.get("p_ficha_D"),
                "q_D_corpus": d.get("q_D") if key != REF else "",
                "q_D_calibrado": d.get("q_D_calibrado"),
                "q_D_solo_controles": ajustado_sub.get(key, (None, None, None))[2],
                "orden_p_tam": c.get("orden_p_tam"), "orden_p_sum": c.get("orden_p_sum"),
                "cotejo_cero": " · ".join(cotejo.get(q, [])) if key[1] == 1 else "",
                "estado": ("sin zona de seis unidades" if not zonas else
                           "D evaluable" if np.isfinite(d.get("p_D", np.nan)) else "D no evaluable"),
            })
    return filas


def ejecutar_ab(cero, huanuco):
    """Repite las funciones de los embudos en memoria con las detecciones originales."""
    sys.path.insert(0, str(comun.REPO / "try-4-m"))
    import embudo

    fichas, h_original = embudo.cargar()
    h = {**h_original, **{k: huanuco[k] for k in ("v", "c", "b", "sp")}}
    res = embudo.correr(fichas, h, dict(embudo.BASE))
    carpeta = comun.REPO / "try-4-m" / "out"
    embudos = leer_csv(carpeta / "embudo.csv")
    for f in cero:
        fichas[ficha_id(f)]["v"] = f["v"]
    res_cero = embudo.correr(fichas, h, dict(embudo.BASE))

    def ordenar(resultado, forma):
        z = resultado["Z"].copy()
        pasos = embudo.PASOS[forma]
        cols = [col for _, col in pasos]
        z["superados"] = z.apply(lambda fila: embudo.alcance(fila, pasos)[0], axis=1)
        z["evaluados"] = z[cols].ne(embudo.NOEV).sum(axis=1)
        z["cumplidos"] = z[["s_forma", "s_comp", "s_tipo_zona", "s_tipo_ficha", "s_color"]].eq(embudo.PASA).sum(axis=1)
        z["tonos_abs"] = z.tonos_r.abs()
        return z.sort_values(["superados", "cumplidos", "evaluados", "orden_sim_4-2-1-4-1-3",
                              "proporcion_sim", "tonos_abs"], ascending=False).drop_duplicates(
                                  ["quipu_id", "record_index"])

    resultados = {}
    for forma in ("A", "B"):
        base = sorted(leer_csv(carpeta / f"candidatos_{forma}.csv"), key=lambda z: int(z["puesto"]))
        base = [{**z, "record_index": int(z["record_index"])} for z in base]
        recuperado = ordenar(res, forma)
        columnas = ["quipu_id", "record_index", "cuerdas", "variante"]
        if recuperado[columnas].to_records(index=False).tolist() != [tuple(z[c] for c in columnas) for z in base]:
            raise RuntimeError(f"El ranking del embudo {forma} difiere de su CSV versionado")
        pasos = [z for z in embudos if z["forma"] == forma]
        if res["emb"][forma][0].pasan.tolist() != [int(z["pasan"]) for z in pasos]:
            raise RuntimeError(f"Los pasos del embudo {forma} difieren de su CSV versionado")
        fin = int(pasos[-1]["pasan"])
        nuevo = ordenar(res_cero, forma).to_dict("records")
        resultados[forma] = {"n_fichas_ranking": len(base), "n_fichas_finales": fin,
                             "n_fichas_finales_cero": len(embudo.final_set(res_cero, forma)),
                             "QU1001_pasa": pasos[-1]["QU1001_pasa_este_paso"] == "True",
                             "QU1001_pasa_cero": embudo.qu1001_pasa(res_cero, forma),
                             "QU0287_sale": any(z["quipu_id"] == "QU0287" and z["cae_en"] == "supera todo"
                                               for z in base),
                             "QU0287_puesto": next((z["puesto"] for z in base if z["quipu_id"] == "QU0287"), ""),
                             "top_5_base": lista(base, 5), "top_5_cero_verificado": lista(nuevo, 5),
                             "top_5_sin_espacio": lista(base, 5)}
    return resultados


def comparar(salidas, ab):
    parametros_ab = ("intrusas ≤3; unicidad por variante; valores ≥10; corte calibrado en QU1001; "
                     "α unidad 0,001 y búsqueda 2–1000; repartos ≥100 y ≥2, ≥50 %")
    parametros_cd = ("intrusas ≤3; V4 periodo 3–5, unión de grupos ≤3 y tramo máximo de seis; "
                     "dominante por primera aparición en empates")
    coherencia_ab = ("V1–V4 admiten espacio o color; alternancia final de dos colores locales; "
                     "orden mayor solo como desempate; tipo obligatorio ")
    coherencia_cd = ("V1–V4 admiten espacio o color; orden mayor explícito, color local "
                     "y tipo de cuenta descriptivo")
    base = salidas["null", "completa"]
    cero = salidas["cero_verificado", "completa"]
    sin_esp = salidas["null", "sin_espacio"]
    filas = []
    for f, texto in (("A", "de zona"), ("B", "de ficha")):
        filas.append({"forma": f, "criterio_final": "todos los pasos", **ab[f],
                      "cifra_de_azar": "tasa de composición por tramos del mismo largo y binomial de unidad; "
                      "la independencia se coteja en un análisis aparte",
                      "parametros_equipo": parametros_ab,
                      "coherencia_mentoria": coherencia_ab + texto,
                      "nota_espacio": "El hueco previo es descriptivo; V2 usa huecos para detectar zonas."})
    for f, pasa, razon, extra in (
            ("C", base["ref"]["frente_C"] == 1, "frente de Pareto 1",
             "objetivos, tratamiento de faltantes y desempates"),
            ("D", base["ref"]["q_D"] <= Q_FICHA, "q_D ≤ 0,10",
             "Fisher de mid-p, mínimo 3 pruebas, Bonferroni, BH 0,10 e independencia del nulo conjunto")):
        mejor = next((z for z in base[f] if z["quipu_id"] == "QU0287"), {})
        filas.append({
            "forma": f, "criterio_final": razon, "n_fichas_ranking": len(base[f]),
            "n_fichas_finales": len(finales(base, f)), "n_fichas_finales_cero": len(finales(cero, f)),
            "QU1001_pasa": pasa, "QU1001_pasa_cero": (cero["ref"]["frente_C"] == 1 if f == "C"
                                                     else cero["ref"]["q_D"] <= Q_FICHA),
            "QU0287_sale": any(z["quipu_id"] == "QU0287" for z in finales(base, f)),
            "QU0287_puesto": mejor.get("puesto"),
            "top_5_base": lista(base[f], 5), "top_5_cero_verificado": lista(cero[f], 5),
            "top_5_sin_espacio": lista(sin_esp[f], 5),
            "cifra_de_azar": ("mid-p por criterio en la dominancia" if f == "C"
                             else "mid-p por criterio, p Fisher, q BH y observado vs esperado"),
            "parametros_equipo": parametros_cd + "; " + extra,
            "coherencia_mentoria": coherencia_cd,
            "nota_espacio": "Se retira la prueba del hueco previo; V2 sigue usando huecos para detectar zonas.",
        })
    for f in filas:
        anterior = set(f["top_5_base"].split())
        for variante in ("cero_verificado", "sin_espacio"):
            f["comunes_top_5_" + variante] = len(anterior & set(f["top_5_" + variante].split()))
    return filas


def figuras(resultado, azar, carpeta, fichas):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ref = resultado["ref"]
    dib = ["# Zonas de try-5-m", "# ┊ cambio de grupo · | cambio de color · ┊…┊ salto · ? faltante", ""]
    for metodo, seleccion in (("Referencia", [ref]), ("Top 5 C", resultado["C"][:5]),
                              ("Top 5 D", resultado["D"][:5])):
        dib.append("## " + metodo)
        for z in seleccion:
            titulo = f"{z['quipu_id']}/{z['record_index']} · {z['cuerdas']} · {z['variantes']}"
            info = (f"Frente C={z['frente_C']} · criterios C={z['n_criterios_evaluados']} · "
                    f"p_D={z['p_D']:.4g} · q_D={z['q_D']:.4g}")
            dib.append(comun.diagrama(titulo, fichas[ficha_id(z)], z["_partes"],
                                      info.replace("nan", "no evaluable")))
    (carpeta / "diagramas.txt").write_text("\n".join(dib), encoding="utf-8")

    fig, (ax, barras) = plt.subplots(1, 2, figsize=(12, 4.5), layout="constrained")
    for frente, color, texto, orden in ((False, "#a5b3bc", "Frentes posteriores", 1),
                                         (True, "#28628b", "Frente 1 en 5D", 2)):
        puntos = [z for z in resultado["zonas"] if np.isfinite(z["comp_midp"]) and
                  (z["frente_C"] == 1) == frente and not z["referencia"]]
        ax.scatter([-math.log10(z["comp_midp"]) for z in puntos],
                   [-math.log10(z["orden_midp"]) for z in puntos], s=21, color=color, alpha=0.75,
                   label=texto, zorder=orden)
    x, y = [-math.log10(ref[p + "_midp"]) for p in ("comp", "orden")]
    ax.scatter(x, y, color="#b93823", marker="*", s=145, zorder=3, label="QU1001 (7–21)")
    ax.set(xlabel="Composición (−log₁₀ mid-p)", ylabel="Orden mayor (−log₁₀ mid-p)",
           title="Proyección de los frentes de Pareto")
    ax.legend(loc="best", frameon=False)
    nombres = {"comp": "Composición", "color": "Color", "esp": "Espacio", "orden": "Orden",
               "p_D": "p de zona", "q_D": "q de ficha"}
    yy = np.arange(len(azar))
    barras.barh(yy - 0.17, [z["observados"] for z in azar], 0.32, color="#28628b", label="Observados")
    barras.barh(yy + 0.17, [z["esperados"] for z in azar], 0.32, color="#d59345", label="Esperados")
    barras.set_yticks(yy, [nombres[z["criterio"]] for z in azar])
    barras.invert_yaxis()
    barras.set(xlabel="Zonas o fichas con p/q bajo el umbral", title="Cifras de azar del corpus")
    barras.legend(loc="best", frameon=False)
    for panel in (ax, barras):
        panel.spines[["top", "right"]].set_visible(False)
    fig.savefig(carpeta / "formas.png", dpi=160)
    plt.close(fig)


def veredicto(comparacion):
    d = next(f for f in comparacion if f["forma"] == "D")
    if not d["QU1001_pasa"]:
        return ("C para priorizar estructuras compatibles y D como contraste exploratorio. "
                "A/B quedan sin candidatos y D no recupera QU1001 tras el ajuste BH.")
    return ("C para priorizar estructuras compatibles y D para cuantificar la evidencia bajo sus nulos. "
            "D recupera QU1001 tras BH; A/B quedan sin candidatos.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cero-verificado", action="store_true",
                        help="publica las tablas y la figura del cero verificado en out/cero_verificado/")
    args = parser.parse_args()
    inicio = perf_counter()
    politica = "cero_verificado" if args.cero_verificado else "null"
    out = comun.OUT / "cero_verificado" if args.cero_verificado else comun.OUT
    out.mkdir(parents=True, exist_ok=True)
    ref = comun.cargar_huanuco()
    fichas = {politica_: [*comun.cargar_corpus(politica_ == "cero_verificado"), ref]
              for politica_ in ("null", "cero_verificado")}
    if len(fichas["null"]) != 588 or list(map(ficha_id, fichas["null"])) != list(map(ficha_id, fichas["cero_verificado"])):
        raise RuntimeError("Se esperaban las mismas 587 fichas del corpus más QU1001")
    rotas = {"QU0290": 31, "QU0291": 28}
    for f in fichas["cero_verificado"]:
        if f["quipu_id"] in rotas and f["record_index"] == 1:
            rota = f["orden"].index(rotas[f["quipu_id"]])
            if not np.isnan(f["v"][rota]):
                raise RuntimeError(f"La cuerda rota de {f['quipu_id']} debe seguir como NULL")

    salidas, azar, tiempos = {}, [], {}
    sin_esp = tuple(p for p in PRUEBAS if p != "esp")
    for pol, entradas in fichas.items():
        t = perf_counter()
        zonas = [z for f in entradas for z in evaluar_zonas(f)]
        hz = [z for z in zonas if z["referencia"]]
        if [(z["cuerdas"], z["variantes"]) for z in hz] != [("7-21", "V1_2+4 · V3_alterna")]:
            raise RuntimeError("La zona de QU1001 debe ser 7–21 por V1 y V3")
        if pol == "null":
            comprobar_variantes(zonas)
        for nombre, pruebas, con_forma in (("completa", PRUEBAS, True),
                                           ("sin_forma", PRUEBAS, False),
                                           ("sin_espacio", sin_esp, True)):
            r = correr(entradas, zonas, pruebas, con_forma)
            salidas[pol, nombre] = r
            if nombre == "sin_forma":
                continue
            por_ficha = r["fichas"]
            grupos = {"corpus": {k: v for k, v in por_ficha.items() if k != REF}}
            if nombre == "completa":
                grupos.update(calibracion=por_ficha,
                              controles={k: v for k, v in por_ficha.items() if k[0] in CONTROL})
            for panel, grupo in grupos.items():
                azar.extend({"politica": pol, "variante": nombre, **fila}
                            for fila in cifras_azar(grupo, panel, pruebas))
        tiempos[pol] = perf_counter() - t

    r = salidas[politica, "completa"]
    az = [z for z in azar if z["politica"] == politica and z["variante"] == "completa" and z["panel"] == "corpus"]
    with TemporaryDirectory(prefix=".matplotlib-", dir=out) as config:
        os.environ["MPLCONFIGDIR"] = config
        ab = ejecutar_ab(fichas["cero_verificado"][:-1], ref)
        figuras(r, az, out, {ficha_id(f): f for f in fichas[politica]})
    cmp = comparar(salidas, ab)
    tablas = {"zonas": sorted(r["zonas"], key=lambda z: (ficha_id(z), z["zona"])),
              "ranking_C": r["C"], "ranking_D": r["D"], "azar": azar,
              "controles": controles(salidas, fichas), "comparacion_formas": cmp,
              "sensibilidad": sensibilidad(salidas, fichas)}
    for nombre, filas in tablas.items():
        escribir_csv(out / f"{nombre}.csv", filas)

    h = r["ref"]
    print(f"Tiempos: NULL {tiempos['null']:.2f} s · cero verificado {tiempos['cero_verificado']:.2f} s"
          f" · total {perf_counter() - inicio:.2f} s")
    print(f"QU1001 · {h['cuerdas']} · frente C {h['frente_C']} · p_D={h['p_D']:.6g} · "
          f"q_D calibrado={h['q_D']:.6g} · p orden tam={h['orden_p_tam']:.6g}, sum={h['orden_p_sum']:.6g}")
    print(f"Top 5 C: {lista(r['C'], 5)}")
    print(f"Top 5 D: {lista(r['D'], 5)}")
    print("Azar, observado / esperado:")
    for z in az:
        print(f"  {z['criterio']}: {z['observados']} / {z['esperados']:.4g} "
              f"(p global={z['p_global']:.4g}, n={z['evaluables']})")
    print("Veredicto:", veredicto(cmp))
    print("Salidas:", out.relative_to(comun.REPO))


if __name__ == "__main__":
    main()
