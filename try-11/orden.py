"""Pruebas del orden de categorías, grupos y cuerdas (try-11/SPEC.md)."""
import argparse
import csv
import json
import math
import os
import resource
import sqlite3
import sys
from collections import Counter, defaultdict
from contextlib import closing
from itertools import groupby, permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

# El módulo compartido pertenece a otro intento. Evitar escribir archivos allí.
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "try-5-m"))

import numpy as np
from numba import njit

import comun

REGLAS = ("R0", "R1", "R2", "R3")
CONTROLES = {
    "QU0287": "Puruchuco, UR063: seis columnas",
    "QU0297": "Puruchuco, UR073",
    "QU0288": "Puruchuco, UR064",
    "QU0292": "Puruchuco, UR068: sumandos A, B y C",
    "QU0290": "Puruchuco, UR066: total",
    "QU0291": "Puruchuco, UR067: total",
    "QU0131": "Urton 2025: suma interna",
    "QU0067": "Urton 2025: formato proporcional",
    "QU0048": "try-10: suma interna",
    "QU1001": "Huánuco: reconstrucción depurada",
}
ESTADISTICOS = ("E_prop", "E_total", "E_forma", "e_prop")
FUENTES = ("principal", "sensibilidad_SPACING")
TAM_REF = ((4, 2, 1, 4, 1, 3), (2, 2, 1, 4, 1, 3))
SUM_REF = ((360, 440, 240, 180, 40, 120), (180, 440, 240, 180, 40, 120))
PERMUTACIONES = np.array(list(permutations(range(6))))
ALFAS = (0.05, 0.01)
META = ("quipu_id", "record_index", "alias", "museum", "provenance", "region", "control", "regla")

SQL = """
SELECT c.quipu_id, c.record_index, c.recorded_order, c.cord_id, c.total_value,
       c.color_pattern, c.okr_group_id, c.group_spacing_cm, c.value_status, o.TERMINATION
FROM cord AS c
LEFT JOIN okr_cord AS o ON c.cord_id LIKE 'okr:%'
    AND o.CORD_ID = CAST(substr(c.cord_id, instr(c.cord_id, 'cord:') + 5) AS INT)
WHERE c.okr_level = 1 AND c.quipu_id <> 'QU1001'
ORDER BY c.quipu_id, c.record_index, c.recorded_order, c.cord_id
"""


def metadatos(ficha, regla, region="todas"):
    if ficha is None:
        return dict.fromkeys(META) | {"region": region, "regla": regla}
    return {campo: ficha[campo] for campo in META[:-1]} | {"regla": regla}


def huecos_medidos(grupos, clusters):
    """Usa el ordinal de OKR para corroborar la sucesión física de las fronteras."""
    posiciones = [clusters.get(g) for g in grupos]
    orden_fisico = sorted(
        (i for i, p in enumerate(posiciones) if p is not None),
        key=lambda i: (posiciones[i][0], np.nan_to_num(posiciones[i][1], nan=np.inf), i),
    )
    vecinos = set(zip(orden_fisico, orden_fisico[1:]))
    huecos = np.full(len(grupos), np.nan)
    for i, (actual, siguiente) in enumerate(zip(posiciones, posiciones[1:])):
        if (i, i + 1) in vecinos:
            hueco = siguiente[1] - actual[2]
            if 0 <= hueco <= 100:
                huecos[i] = hueco
    return huecos


def cargar():
    db = ROOT.parent / "data" / "large" / "quipus.sqlite"
    fichas = []
    with closing(sqlite3.connect(f"{db.as_uri()}?mode=ro", uri=True)) as con:
        inventario = {
            q: (alias, museo, prov)
            for q, alias, museo, prov in con.execute("SELECT quipu_id, alias, museum, provenance FROM quipu")
        }
        clusters = {
            g: (ordinal, np.nan if ini is None else ini, np.nan if fin is None else fin)
            for g, ordinal, ini, fin in con.execute(
                """SELECT CLUSTER_ID, ORDINAL, START_POSITION, END_POSITION
                   FROM okr_cord_cluster WHERE CLUSTER_LEVEL = 1 AND ORDINAL IS NOT NULL"""
            )
        }
        for (q, ri), filas in groupby(con.execute(SQL), key=lambda r: r[:2]):
            _, _, orden, ids, datos, colores, grupos, spacing, estado, terminacion = zip(*filas)
            b = comun.grupos(grupos)
            sp = np.array([spacing[a] for a, _ in b], dtype=float)
            fuente = "SPACING" if ids[0].startswith("as1_as9:") else "MEDIDO"
            medido = huecos_medidos([grupos[a] for a, _ in b], clusters) if fuente == "MEDIDO" else sp
            estado = np.array(estado)
            term = np.array([t or "" for t in terminacion])
            cero = estado == "no_knots"
            r0 = np.where(estado == "available", np.array(datos, dtype=float), np.nan)
            r1 = np.where(cero, 0, r0)
            r2 = np.where(cero & np.isin(term, ("K", "U", "D")), 0, r0)
            r3 = np.where(np.isin(term, ("B", "R")), np.nan, r2)
            alias, museo, prov = inventario[q]
            n_term = int(np.count_nonzero(term != ""))
            n_rotas = int(np.count_nonzero(term == "B"))
            fichas.append(dict(
                quipu_id=q, record_index=ri, alias=alias, museum=museo, provenance=prov,
                region=comun.region(prov), control=q in CONTROLES, orden=orden, ids=ids,
                b=b, c=[c or "" for c in colores], sp=medido, spacing=sp, hueco_fuente=fuente,
                valores=dict(zip(REGLAS, (r0, r1, r2, r3))), estado=estado, term=term,
                n_terminaciones=n_term, n_rotas=n_rotas, frac_rotas=n_rotas / n_term if n_term else np.nan,
            ))
    ref = comun.cargar_huanuco()
    ref.update(
        museum=None, control=True, spacing=ref["sp"], hueco_fuente="ILUSTRATIVO",
        valores=dict.fromkeys(REGLAS, ref["v"]), n_terminaciones=0, n_rotas=0, frac_rotas=np.nan,
    )
    return fichas, ref


def sumas_partes(valores, partes):
    return np.array([valores[a:b].sum() for a, b in partes])


def dato(x):
    """Los valores del corpus son enteros. Los faltantes de una lista van como null."""
    return int(x) if np.isfinite(x) else None


def lista(valores):
    return json.dumps(valores, separators=(",", ":"), ensure_ascii=False)


def prueba_cero(fichas):
    origen = fichas[("QU0292", 1)]
    destinos = [fichas[(q, 1)] for q in ("QU0291", "QU0290")]
    detalle = []
    for regla in REGLAS[:3]:
        for destino in destinos:
            for i in range(20):
                cuerdas = (
                    ("A", origen, 14 + i), ("B", origen, 34 + i), ("C", origen, 54 + i),
                    ("total", destino, 13 + i),
                )
                fila = metadatos(destino, regla) | {"posicion": i + 1, "origen": origen["quipu_id"]}
                valores = []
                for nombre, ficha, orden in cuerdas:
                    j = ficha["orden"].index(orden)
                    v = ficha["valores"][regla][j]
                    valores.append(v)
                    fila.update({
                        f"{nombre}_orden": orden, f"{nombre}_cord_id": ficha["ids"][j],
                        f"{nombre}_value_status": ficha["estado"][j],
                        f"{nombre}_terminacion": ficha["term"][j], f"{nombre}_valor": v,
                    })
                suma = sum(valores[:3])
                diferencia = valores[3] - suma
                if np.isnan(diferencia):
                    clase = "no evaluable"
                elif diferencia == 0:
                    clase = "igual"
                elif abs(diferencia) <= max(1, 0.002 * abs(suma)):
                    clase = "cercana"
                else:
                    clase = "distinta"
                detalle.append(fila | {"suma_ABC": suma, "diferencia": diferencia, "resultado": clase})
    resumen = []
    for regla in REGLAS[:3]:
        for f in (None, *destinos):
            casos = [r for r in detalle if r["regla"] == regla and (f is None or r["quipu_id"] == f["quipu_id"])]
            clases = Counter(r["resultado"] for r in casos)
            resumen.append(metadatos(f, regla) | {
                "nivel": "Puruchuco", "posiciones": len(casos),
                **{clase.replace(" ", "_"): clases[clase] for clase in ("igual", "cercana", "distinta", "no evaluable")},
            })
    return detalle, resumen


def resumen_ceros(fichas, regiones):
    filas = []
    for regla in REGLAS:
        for region in regiones:
            fs = [f for f in fichas if region == "todas" or f["region"] == region]
            nuevos_ceros = ganan_grupo = ganados = perdidos = 0
            for f in fs:
                r0, actual = [f["valores"][r] for r in ("R0", regla)]
                nuevos_ceros += np.count_nonzero(np.isnan(r0) & (actual == 0))
                antes, despues = (np.isfinite(sumas_partes(v, f["b"])) for v in (r0, actual))
                ganan_grupo += np.any(~antes & despues)
                ganados += np.count_nonzero(~antes & despues)
                perdidos += np.count_nonzero(antes & ~despues)
            filas.append(metadatos(None, regla, region) | {
                "nivel": "corpus", "n_fichas": len(fs), "n_cuerdas": sum(len(f["orden"]) for f in fs),
                "n_cuerdas_nuevos_ceros": nuevos_ceros, "n_fichas_ganan_grupo": int(ganan_grupo),
                "n_grupos_ganados": ganados, "n_grupos_perdidos": perdidos,
            })
    return filas


def referencias_enteras(referencias):
    base = math.lcm(*(sum(r) for r in referencias))
    return base, np.array([np.array(r) * (base // sum(r)) for r in referencias])


REFERENCIAS = {"tam": referencias_enteras(TAM_REF), "sum": referencias_enteras(SUM_REF)}


def orden_exacto(valores, estadistico, invertido=False):
    """Compara distancias de variación total en una escala entera para respetar empates."""
    if not np.all(np.isfinite(valores)) or np.sum(valores) <= 0:
        return None
    valores = np.array(valores, dtype=np.int64)
    base, refs = REFERENCIAS[estadistico]
    if invertido:
        refs = refs[:, ::-1]
    denominador = 2 * base * int(valores.sum())
    distancias = abs(valores[PERMUTACIONES][:, None, :] * base - refs * valores.sum()).sum(axis=2).min(axis=1)
    soporte, frecuencias = np.unique(distancias, return_counts=True)
    acumuladas = frecuencias.cumsum()
    p = acumuladas[np.searchsorted(soporte, distancias[0])] / len(PERMUTACIONES)
    return {
        "s": 1 - int(distancias[0]) / denominador, "p": p,
        "pmf": lista([[1 - int(d) / denominador, int(n)] for d, n in zip(soporte, frecuencias)]),
        **{f"azar_{int(100 * a):02d}": frecuencias[acumuladas <= round(a * len(PERMUTACIONES))].sum()
           / len(PERMUTACIONES) for a in ALFAS},
    }


def resultados_zona(valores, partes):
    tam = np.array([b - a for a, b in partes])
    sumas = sumas_partes(valores, partes)
    resultados = {"tamanos": lista(tam.tolist()), "sumas": lista([dato(s) for s in sumas])}
    for nombre, vector in (("tam", tam), ("sum", sumas)):
        for invertir in (False, True):
            res = orden_exacto(vector, nombre, invertir)
            sufijo = f"_{nombre}" + ("_invertido" if invertir else "")
            for campo in ("s", "p", "pmf", "azar_05", "azar_01"):
                resultados[campo + sufijo] = res[campo] if res is not None else None
    return resultados


def etiqueta_hueco(ficha, fuente):
    original = ficha["hueco_fuente"]
    return "SPACING" if fuente == "sensibilidad_SPACING" and original == "MEDIDO" else original


def zonas_ficha(ficha, fuente, sp):
    zonas = []
    for z in comun.zonas(ficha | {"v": ficha["valores"]["R2"], "sp": sp}):
        partes = z["partes"]
        desde, hasta = ficha["orden"][partes[0][0]], ficha["orden"][partes[-1][1] - 1]
        estructural = {
            "analisis_hueco": fuente,
            "hueco_fuente": etiqueta_hueco(ficha, fuente),
            "zona": f"{desde}–{hasta}",
            "partes": lista([[ficha["orden"][a], ficha["orden"][b - 1]] for a, b in partes]),
            "variantes": "|".join(z["variantes"]), "intrusas": z["intrusas"], "duplicado": z["duplicado"],
            "frac_rotas": ficha["frac_rotas"],
        }
        for regla in REGLAS:
            fila = metadatos(ficha, regla) | estructural | resultados_zona(ficha["valores"][regla], partes)
            zonas.append((fila, partes))
    return zonas


def poisson_binomial(probabilidades, observados):
    if observados == 0:
        return 1.0
    pmf = np.zeros(len(probabilidades) + 1)
    pmf[0] = 1
    for i, p in enumerate(probabilidades, 1):
        pmf[1:i + 1] = (1 - p) * pmf[1:i + 1] + p * pmf[:i]
        pmf[0] *= 1 - p
    return min(1.0, float(pmf[observados:].sum()))


def global_categorias(zonas, regiones):
    globales = []
    for fuente in FUENTES:
        for regla in REGLAS:
            fs = [z for z in zonas if z["regla"] == regla and z["analisis_hueco"] == fuente]
            for region in regiones:
                rs = [z for z in fs if region == "todas" or z["region"] == region]
                for variante in ("todas", *comun.VARIANTES):
                    vs = [z for z in rs if variante == "todas" or variante in z["variantes"].split("|")]
                    for estadistico in ("tam", "sum"):
                        for sentido, ext in (("canonico", ""), ("invertido", "_invertido")):
                            sufijo = f"_{estadistico}{ext}"
                            evaluadas = [z for z in vs if z["p" + sufijo] is not None]
                            for alfa in ALFAS:
                                n = sum(z["p" + sufijo] <= alfa for z in evaluadas)
                                qs = [z[f"azar_{int(100 * alfa):02d}" + sufijo] for z in evaluadas]
                                globales.append(metadatos(None, regla, region) | {
                                    "analisis_hueco": fuente, "variante": variante,
                                    "estadistico": f"S_{estadistico}", "sentido": sentido, "alfa": alfa,
                                    "n_zonas": len(vs), "n_evaluables": len(evaluadas),
                                    "observados": n, "esperados": sum(qs),
                                    "p": poisson_binomial(qs, n) if qs else None,
                                })
    return globales


def insertar(ficha, frontera, unidades, paleta, hueco_interno):
    """Conserva dos grupos (2 + 4 tramos), incluso cuando cambia el orden de las unidades."""
    punto = ficha["b"][frontera][0]
    v = ficha["valores"]["R2"]
    c = ficha["c"]
    offset = punto + np.cumsum([0, *(len(u) for u in unidades)])
    partes = list(zip(offset[:-1], offset[1:]))
    n = offset[-1] - punto
    grupos = ficha["b"][:frontera] + [(punto, offset[2]), (offset[2], offset[-1])]
    grupos += [(a + n, b + n) for a, b in ficha["b"][frontera:]]
    colores = [paleta[i % 2] for i, u in enumerate(unidades) for _ in u]
    espacio = ficha["sp"]
    exterior = espacio[frontera - 1] / 2
    sp = np.r_[espacio[:frontera - 1], exterior, hueco_interno, exterior, espacio[frontera:]]
    sintetica = dict(v=np.concatenate([v[:punto], *unidades, v[punto:]]),
                     c=c[:punto] + colores + c[punto:], b=grupos, sp=sp)
    return sintetica, partes


def potencia(fichas, ref, partes_ref, rng):
    elegibles = [f for f in fichas if len(f["b"]) >= 2 and len(set(f["c"]) - {""}) >= 2]
    detalle = []
    for i in rng.choice(len(elegibles), size=200, replace=False):
        f = elegibles[i]
        frontera = int(rng.integers(1, len(f["b"])))
        paleta = rng.choice(sorted(set(f["c"]) - {""}), size=2, replace=False).tolist()
        orden_senuelo = rng.permutation(6)
        local = ref["v"][partes_ref[0][0]:partes_ref[-1][1]]
        perturbar = rng.random(len(local)) < 0.20
        cambios = np.where(perturbar, rng.choice([0.9, 1.1], len(local)), 1)
        faltantes = rng.random(len(local)) < 0.10
        for escala in (1, 0.1, 5):
            v = np.where(faltantes, np.nan, local * escala * cambios)
            unidades = [v[a - partes_ref[0][0]:b - partes_ref[0][0]] for a, b in partes_ref]
            for tipo, orden in (("canónico", range(6)), ("señuelo", orden_senuelo)):
                nuevo = [unidades[j] for j in orden]
                sintetica, partes = insertar(f, frontera, nuevo, paleta, ref["sp"][2])
                zona = next((z for z in comun.zonas(sintetica) if z["partes"] == partes), None)
                tam = orden_exacto([len(u) for u in nuevo], "tam") if zona else None
                # La unidad mínima tras escala y ruido puede ser una centésima.
                sumas = np.rint(np.array([u.sum() for u in nuevo]) * 100)
                suma = orden_exacto(sumas, "sum") if zona else None
                detalle.append(metadatos(f, "R2") | {
                    "nivel": "anfitriona", "escala": escala, "tipo": tipo, "frontera_grupo": frontera,
                    "paleta": lista(paleta), "orden_unidades": lista([int(j) + 1 for j in orden]),
                    "n_perturbadas": int(perturbar.sum()), "n_faltantes": int(faltantes.sum()),
                    "variantes": "|".join(zona["variantes"]) if zona else "",
                    "detectada": zona is not None, "p_tam": tam["p"] if tam else None,
                    "p_sum": suma["p"] if suma else None, "azar_tam_05": tam["azar_05"] if tam else None,
                    "azar_sum_05": suma["azar_05"] if suma else None,
                })
    resumen = []
    for escala in (1, 0.1, 5):
        for tipo in ("canónico", "señuelo"):
            filas = [d for d in detalle if d["escala"] == escala and d["tipo"] == tipo]
            fila = metadatos(None, "R2") | {
                "nivel": "resumen", "escala": escala, "tipo": tipo, "n_anfitrionas": len(filas),
                "n_detectadas": sum(d["detectada"] for d in filas),
            }
            for est in ("tam", "sum"):
                ps = [d[f"p_{est}"] for d in filas if d[f"p_{est}"] is not None]
                fila.update({f"n_eval_{est}": len(ps), f"n_hit_{est}": sum(p <= 0.05 for p in ps),
                             f"esperados_{est}": sum(d[f"azar_{est}_05"] or 0 for d in filas)})
            resumen.append(fila)
    return resumen + detalle


@njit
def en_proporcion(a, b):
    return a >= 10 and b >= 10 and (a == b or a == 2 * b or b == 2 * a or a == 10 * b or b == 10 * a)


@njit
def cuenta_grupos(sumas, tamanos, ordenes):
    n = len(tamanos)
    cuentas = np.zeros((len(ordenes), 3), dtype=np.int32)
    for i, orden in enumerate(ordenes):
        for j, ix in enumerate(orden):
            a = sumas[ix]
            if j + 1 < n:
                sig = orden[j + 1]
                cuentas[i, 0] += en_proporcion(a, sumas[sig])
                cuentas[i, 2] += tamanos[ix] >= 2 and tamanos[ix] == tamanos[sig]
            if np.isnan(a):
                continue
            tolerancia = max(1.0, 0.01 * abs(a))
            coincide = False
            for lado in (-1, 1):
                subtotal = 0.0
                for k in range(1, 7):
                    vecino = j + k * lado
                    if vecino < 0 or vecino >= n:
                        break
                    parte = sumas[orden[vecino]]
                    if np.isnan(parte):
                        break
                    subtotal += parte
                    if k >= 2 and abs(a - subtotal) <= tolerancia:
                        coincide = True
                        break
                if coincide:
                    break
            cuentas[i, 1] += coincide
    return cuentas


@njit
def cuenta_cuerdas(valores, ordenes, cuentas):
    for i, orden in enumerate(ordenes):
        for j in range(1, len(orden)):
            cuentas[i] += en_proporcion(valores[orden[j - 1]], valores[orden[j]])


def detalle_totales(sumas):
    cotejos = []
    n_ventanas = 0
    for j, total in enumerate(sumas):
        if np.isnan(total):
            continue
        for k in range(2, 7):
            for inicio, fin in ((j - k, j), (j + 1, j + k + 1)):
                if inicio < 0 or fin > len(sumas):
                    continue
                suma = sumas[inicio:fin].sum()
                if np.isnan(suma):
                    continue
                n_ventanas += 1
                if abs(total - suma) <= max(1, 0.01 * abs(total)):
                    cotejos.append([j + 1, inicio + 1, fin, int(total), int(suma)])
    return n_ventanas, lista(cotejos)


def replicas(rng, n, b):
    orden = np.arange(n, dtype=np.int32)
    resultado = np.empty((b + 1, n), dtype=np.int32)
    resultado[0] = orden
    rng.permuted(np.broadcast_to(orden, (b, n)), axis=1, out=resultado[1:])
    return resultado


def evaluar_calibracion(cuentas):
    frecuencias = np.bincount(cuentas)
    cola = frecuencias[::-1].cumsum()[::-1]
    p = cola[cuentas] / len(cuentas)
    return p[0], (p <= 0.05)


def orden_grupos(ficha, rng, b):
    grupos = ficha["b"]
    tamanos = np.array([z - a for a, z in grupos])
    perm_grupos = replicas(rng, len(grupos), b)
    nulas_grupos = {}
    sumas = {}
    for regla, v in ficha["valores"].items():
        sumas[regla] = sumas_partes(v, grupos)
        clave = sumas[regla].tobytes()
        if clave not in nulas_grupos:
            nulas_grupos[clave] = cuenta_grupos(sumas[regla], tamanos, perm_grupos)

    menores = {regla: np.zeros(b + 1, dtype=np.int32) for regla in REGLAS}
    pares_evaluables = dict.fromkeys(REGLAS, 0)
    evaluable_menor = dict.fromkeys(REGLAS, False)
    for a, z in grupos:
        por_valores = defaultdict(list)
        for regla in REGLAS:
            v = ficha["valores"][regla][a:z]
            elegible = v >= 10
            pares_evaluables[regla] += int(np.count_nonzero(elegible[:-1] & elegible[1:]))
            if np.count_nonzero(elegible) >= 2:
                evaluable_menor[regla] = True
                por_valores[v.tobytes()].append(regla)
        if por_valores:
            perm_cuerdas = replicas(rng, z - a, b)
            for iguales in por_valores.values():
                cuentas = np.zeros(b + 1, dtype=np.int32)
                cuenta_cuerdas(ficha["valores"][iguales[0]][a:z], perm_cuerdas, cuentas)
                for regla in iguales:
                    menores[regla] += cuentas
            del perm_cuerdas
    filas, distribuciones = {}, {}
    for regla in REGLAS:
        s = sumas[regla]
        prop = s >= 10
        completos = np.isfinite(s)
        ventanas, detalle = detalle_totales(s)
        soportes = (
            int(np.count_nonzero(prop[:-1] & prop[1:])), ventanas,
            int(np.count_nonzero((tamanos[:-1] >= 2) & (tamanos[1:] >= 2))),
            pares_evaluables[regla],
        )
        evaluables = (prop.sum() >= 2, completos.sum() >= 3, (tamanos >= 2).sum() >= 2, evaluable_menor[regla])
        fila = metadatos(ficha, regla) | {
            "n_cuerdas": len(ficha["orden"]), "n_grupos": len(grupos),
            "n_grupos_completos": int(completos.sum()), "n_valores_conocidos": int(np.isfinite(ficha["valores"][regla]).sum()),
            "n_terminaciones": ficha["n_terminaciones"], "n_rotas": ficha["n_rotas"], "frac_rotas": ficha["frac_rotas"],
            "tamanos_grupo": lista(tamanos.tolist()), "sumas_grupo": lista([dato(x) for x in s]),
            "E_total_detalle": detalle, "n_estadisticos_mayor": int(sum(evaluables[:3])),
            "n_estadisticos": int(sum(evaluables)), "B": b,
        }
        nulas = (*nulas_grupos[s.tobytes()].T, menores[regla])
        for nombre, evaluar, soporte, nula in zip(ESTADISTICOS, evaluables, soportes, nulas):
            fila["n_" + nombre] = soporte
            if evaluar:
                p, flags = evaluar_calibracion(nula)
                fila[nombre] = int(nula[0])
                fila[nombre + "_p"] = p
                fila[nombre + "_azar_05"] = float(flags.mean())
                distribuciones[(regla, nombre)] = nula, flags
            else:
                for campo in (nombre, nombre + "_p", nombre + "_azar_05"):
                    fila[campo] = None
        filas[regla] = fila
    return filas, distribuciones


def ajustar_bh(filas, campo, destino):
    evaluadas = [f for f in filas if f[campo] is not None]
    for f in filas:
        f[destino] = None
    for f, q in zip(evaluadas, comun.bh([f[campo] for f in evaluadas])):
        # Estabiliza la comparación en el umbral cuando q = 0,05 en aritmética exacta.
        f[destino] = round(float(q), 15)


def orden_mayor_menor(fichas, ref, regiones, rng, b):
    agregados = defaultdict(lambda: np.zeros((2, b + 1), dtype=np.int64))
    conteos = Counter()
    detalles = []
    for f in [*fichas, ref]:
        filas, distribuciones = orden_grupos(f, rng, b)
        detalles.extend(filas.values())
        if f is ref:
            continue
        for (regla, est), (cuentas, flags) in distribuciones.items():
            for region in ("todas", f["region"]):
                clave = (regla, est, region)
                agregados[clave][0] += cuentas
                agregados[clave][1] += flags
                conteos[clave] += 1
    # Ajustes por estadístico y regla. La referencia queda fuera de la familia.
    for regla in REGLAS:
        fs = [f for f in detalles if f["regla"] == regla and f["quipu_id"] != "QU1001"]
        for est in ESTADISTICOS:
            ajustar_bh(fs, est + "_p", est + "_q")
    resumen = []
    for regla in REGLAS:
        for region in regiones:
            for nombre in ESTADISTICOS:
                clave = (regla, nombre, region)
                cuentas, flags = agregados[clave]
                n = conteos[clave]
                media, desviacion = cuentas[1:].mean(), cuentas[1:].std()
                resumen.append(metadatos(None, regla, region) | {
                    "estadistico": nombre, "orden": "menor" if nombre == "e_prop" else "mayor", "B": b,
                    "n_fichas_evaluables": n, "observados": int(cuentas[0]) if n else None,
                    "esperados": media if n else None, "sd_nulo": desviacion if n else None,
                    "z": (cuentas[0] - media) / desviacion if desviacion else None,
                    "p": (1 + np.count_nonzero(cuentas[1:] >= cuentas[0])) / (b + 1) if n else None,
                    "fichas_p05": int(flags[0]) if n else None,
                    "fichas_p05_esperadas": flags.mean() if n else None,
                    "p_fichas_p05": (1 + np.count_nonzero(flags[1:] >= flags[0])) / (b + 1) if n else None,
                })
    return detalles, resumen


def macro_ficha(ficha, regla, fuente, sp):
    huecos = sp[:-1]
    n_conocidos = int(np.isfinite(huecos).sum())
    fila = metadatos(ficha, regla) | {
        "analisis_hueco": fuente, "hueco_fuente": etiqueta_hueco(ficha, fuente),
        "nivel": "ficha", "n_fronteras": len(huecos), "n_huecos_conocidos": n_conocidos,
        "huecos_cm": lista([float(h) if np.isfinite(h) else None for h in huecos]), "frac_rotas": ficha["frac_rotas"],
        "macro_balance": None,
    }
    if not len(huecos) or n_conocidos < len(huecos):
        return fila | {"estado": "sin fronteras" if not len(huecos) else "huecos faltantes"}
    maximos = np.flatnonzero(huecos == huecos.max())
    if len(maximos) != 1:
        return fila | {"estado": "empate en hueco mayor"}
    j = maximos[0]
    v = ficha["valores"][regla]
    punto = ficha["b"][j][1]
    izq, der = v[:punto].sum(), v[punto:].sum()
    fila.update(hueco_mayor_cm=huecos[j], frontera_grupo=int(j) + 1,
                ultima_cuerda_izquierda=ficha["orden"][punto - 1], primera_cuerda_derecha=ficha["orden"][punto],
                total_izquierda=dato(izq), total_derecha=dato(der))
    if np.isnan(izq) or np.isnan(der) or max(izq, der) <= 0:
        return fila | {"estado": "valores faltantes o total nulo"}
    prefijos = np.cumsum(v)[[b - 1 for _, b in ficha["b"][:-1]]]
    sufijos = izq + der - prefijos
    razones = np.minimum(prefijos, sufijos) / np.maximum(prefijos, sufijos)
    return fila | {"estado": "evaluable", "macro_balance": min(izq, der) / max(izq, der),
                   "azar_balance_08": float(np.mean(razones >= 0.8))}


def resumen_macro(filas, regiones):
    resumen = []
    for regla in REGLAS:
        for fuente in FUENTES:
            for region in regiones:
                fs = [f for f in filas if f["regla"] == regla and f["analisis_hueco"] == fuente
                      and f["quipu_id"] != "QU1001" and (region == "todas" or f["region"] == region)]
                evaluadas = [f for f in fs if f["macro_balance"] is not None]
                resumen.append(metadatos(None, regla, region) | {
                    "nivel": "resumen", "analisis_hueco": fuente, "n_fichas": len(fs),
                    "n_eval": len(evaluadas), "n_balance_08": sum(f["macro_balance"] >= 0.8 for f in evaluadas),
                    "esperados_balance_08": sum(f["azar_balance_08"] for f in evaluadas),
                })
    return resumen


def clave(fila):
    return fila["quipu_id"], fila["record_index"], fila["regla"]


def mejor_zona(zonas):
    if not zonas:
        return None, None
    return min(
        ((z, min(p for p in (z[0]["p_tam"], z[0]["p_sum"]) if p is not None)) for z in zonas),
        key=lambda zp: zp[1],
    )


def ranking_fichas(grupos, zonas, macros):
    por_zona = defaultdict(list)
    for z in zonas:
        fila, _ = z
        por_zona[(fila["analisis_hueco"], *clave(fila))].append(z)
    por_macro = {(m["analisis_hueco"], *clave(m)): m for m in macros}
    ranking, zonas_elegidas = [], {}
    for fuente in FUENTES:
        for regla in REGLAS:
            filas = []
            for grupo in grupos:
                if grupo["regla"] != regla or grupo["quipu_id"] == "QU1001":
                    continue
                k = (fuente, *clave(grupo))
                candidatas = por_zona[k]
                mejor, p_zona = mejor_zona(candidatas)
                p_cat = min(1, p_zona * len(candidatas)) if mejor else None
                ps_mayor = [grupo[e + "_p"] for e in ESTADISTICOS[:3] if grupo[e + "_p"] is not None]
                p_mayor = min(1, min(ps_mayor) * 3) if ps_mayor else None
                ps = [p for p in (p_cat, p_mayor) if p is not None]
                p_fisher = ps[0] if len(ps) == 1 else None
                if len(ps) == 2:
                    p_fisher = comun.fisher(ps)
                rotas = grupo["frac_rotas"]
                fila = {c: grupo[c] for c in META} | {
                    "analisis_hueco": fuente, "n_zonas": len(candidatas),
                    "n_estadisticos_mayor": grupo["n_estadisticos_mayor"], "n_pruebas": len(ps),
                    "n_cuerdas": grupo["n_cuerdas"], "n_grupos": grupo["n_grupos"],
                    "n_terminaciones": grupo["n_terminaciones"], "n_rotas": grupo["n_rotas"],
                    "frac_rotas": rotas, "mas_mitad_rotas": rotas > 0.5 if np.isfinite(rotas) else None,
                    "p_categorias": p_cat, "p_mayor": p_mayor, "macro_balance": por_macro[k]["macro_balance"],
                    "hueco_fuente": por_macro[k]["hueco_fuente"],
                    **{e + "_p": grupo[e + "_p"] for e in ESTADISTICOS[:3]},
                    "p_fisher": p_fisher,
                }
                if mejor:
                    z, partes = mejor
                    campos = ("zona", "partes", "tamanos", "sumas", "variantes", "p_tam", "p_sum")
                    fila.update({campo: z[campo] for campo in campos})
                    zonas_elegidas[k] = partes
                filas.append(fila)
            ajustar_bh(filas, "p_fisher", "q")
            filas.sort(key=lambda f: (f["p_fisher"] if f["p_fisher"] is not None else np.inf,
                                     f["quipu_id"], f["record_index"]))
            for puesto, f in enumerate(filas, 1):
                f["puesto"] = puesto if f["p_fisher"] is not None else None
            ranking.extend(filas)
    referencia = {(f["analisis_hueco"], *clave(f)): f for f in ranking}
    for f in ranking:
        for regla in ("R0", "R3"):
            otro = referencia[(f["analisis_hueco"], f["quipu_id"], f["record_index"], regla)]
            f[f"puesto_{regla}"] = otro["puesto"]
            f[f"q_{regla}"] = otro["q"]
            f[f"robusto_{regla}"] = (
                max(f["q"], otro["q"]) <= 0.05 if f["q"] is not None and otro["q"] is not None else None
            )
            f[f"top10_{regla}"] = (otro["puesto"] <= 10 if otro["puesto"] is not None else None)
    return ranking, zonas_elegidas


def resultados_controles(grupos, zonas, macro):
    tab_zonas = defaultdict(list)
    for z in zonas:
        f, _ = z
        if f["control"]:
            tab_zonas[(f["analisis_hueco"], *clave(f))].append(z)
    tab_macro = {(f["analisis_hueco"], *clave(f)): f for f in macro}
    filas = []
    for g in grupos:
        if not g["control"]:
            continue
        for fuente in FUENTES:
            k = (fuente, *clave(g))
            zs = tab_zonas[k]
            mejor, _ = mejor_zona(zs)
            fila = g | {
                "analisis_hueco": fuente, "motivo_control": CONTROLES[g["quipu_id"]],
                "n_zonas": len(zs), "macro_balance": tab_macro[k]["macro_balance"],
                "hueco_fuente": tab_macro[k]["hueco_fuente"],
            }
            if mejor:
                z, _ = mejor
                orden_zona = ("zona", "variantes", "tamanos", "sumas", "p_tam", "p_sum",
                              "p_tam_invertido", "p_sum_invertido")
                fila.update({c: z[c] for c in orden_zona})
            filas.append(fila)
    return filas


def es_principal(fila):
    return fila["analisis_hueco"] == "principal" and fila["regla"] == "R2"


def top_diez(ranking):
    return [f for f in ranking if es_principal(f) and f["puesto"] is not None and f["puesto"] <= 10]


def escribir_diagramas(ranking, fichas, grupos, zonas, ruta):
    cabecera = "Top 10 · R2 · hueco principal · ? = valor desconocido\n"
    tablas = [cabecera]
    por_grupo = {clave(g): g for g in grupos}
    for fila in top_diez(ranking):
        q, ri, regla = clave(fila)
        f = fichas[(q, ri)]
        g = por_grupo[(q, ri, regla)]
        partes = zonas.get(("principal", q, ri, regla))
        titulo = f'{fila["puesto"]}. {q} [{ri}] {f["alias"] or ""}'
        balance = fila["macro_balance"]
        balance_texto = f"{balance:.3f}" if balance is not None else "sin evaluar"
        detalle = (
            f'R2 · Fisher p={fila["p_fisher"]:.5g}, q={fila["q"]:.5g}, '
            f'macro_balance={balance_texto}\n'
            f'{fila["n_pruebas"]} componentes · p categorías={fila["p_categorias"]} · '
            f'p orden mayor={fila["p_mayor"]}\n'
            f'Grupos (tamaños, sumas): {g["tamanos_grupo"]}, {g["sumas_grupo"]}\n'
            f'E_prop p={fila["E_prop_p"]} · E_total p={fila["E_total_p"]} · E_forma p={fila["E_forma_p"]}'
        )
        if partes:
            detalle += (
                f'\nZona {fila["zona"]} ({fila["variantes"]}), tamaños {fila["tamanos"]}, sumas {fila["sumas"]}'
                f' · p_tam={fila["p_tam"]} · p_sum={fila["p_sum"]}'
            )
            tablas.append(comun.diagrama(titulo, f | {"v": f["valores"][regla]}, partes, detalle))
        else:
            # El diagrama compartido requiere seis unidades reales.
            sumas = json.loads(g["sumas_grupo"])
            piezas = []
            for i, (a, b) in enumerate(f["b"], 1):
                s = sumas[i - 1]
                piezas.append(f'G{i} [{f["orden"][a]}–{f["orden"][b - 1]}] Σ={s if s is not None else "?"}')
            filas = [" ┊ ".join(piezas[i:i + 4]) for i in range(0, len(piezas), 4)]
            tablas.append("\n".join([titulo, detalle, "Fronteras y sumas de grupos · sin zona de seis unidades",
                                     *filas, ""]))
    ruta.write_text("\n".join(tablas), encoding="utf-8")


def serializar(valor):
    if isinstance(valor, (float, np.floating)) and not math.isfinite(valor):
        return None
    return valor


def escribir_csv(ruta, filas):
    campos = dict.fromkeys(META)
    for fila in filas:
        campos.update(dict.fromkeys(fila))
    with ruta.open("w", newline="", encoding="utf-8") as fh:
        salida = csv.DictWriter(fh, campos)
        salida.writeheader()
        salida.writerows({k: serializar(v) for k, v in f.items()} for f in filas)


def figuras(ceros, categorias, mayor, out):
    with TemporaryDirectory(dir=out) as cache:
        os.environ["MPLCONFIGDIR"] = cache
        import matplotlib
        matplotlib.use("Agg")
        from matplotlib import pyplot as plt

        plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white",
                            "axes.spines.top": False, "axes.spines.right": False, "font.size": 10})
        filas = [f for f in ceros if f["nivel"] == "Puruchuco" and not f["quipu_id"]]
        fig, ax = plt.subplots(figsize=(6.6, 3.7), layout="constrained")
        base = np.zeros(len(filas))
        for campo, etiqueta, color in (
            ("igual", "Igual", "#1b7266"), ("cercana", "Cercana", "#78bcaa"),
            ("distinta", "Distinta", "#b74c39"), ("no_evaluable", "No evaluable", "#cbc9c5"),
        ):
            alturas = [f[campo] for f in filas]
            barras = ax.bar([f["regla"] for f in filas], alturas, bottom=base, color=color, label=etiqueta)
            ax.bar_label(barras, labels=[str(n) if n else "" for n in alturas], label_type="center",
                         color="white" if campo in ("igual", "distinta") else "black")
            base += alturas
        ax.set_ylim(0, 49)
        ax.set_ylabel("Posiciones en UR066 y UR067")
        ax.legend(frameon=False, ncol=4, loc="upper center")
        fig.savefig(out / "fig_cero.png", dpi=150)
        plt.close(fig)

        fig, ejes = plt.subplots(1, 2, figsize=(9.8, 3.9), sharey=True, layout="constrained")
        colores = {"canonico": "#2d7970", "invertido": "#b95643"}
        for est, etiqueta, ax in zip(("S_tam", "S_sum"), ("Tamaños", "Sumas"), ejes):
            for sentido, desplazamiento in (("canonico", -0.19), ("invertido", 0.19)):
                rs = [f for f in categorias if f["analisis_hueco"] == "principal" and f["region"] == "todas"
                      and f["variante"] == "todas" and f["alfa"] == 0.05 and f["estadistico"] == est
                      and f["sentido"] == sentido]
                x = np.arange(len(rs)) + desplazamiento
                ax.bar(x, [f["observados"] for f in rs], color=colores[sentido], width=0.34,
                       label="Canónico" if sentido == "canonico" else "Invertido")
                ax.scatter(x, [f["esperados"] for f in rs], marker="_", color="#202020", s=180,
                           label="Esperados" if sentido == "canonico" else None, zorder=3)
            ax.set_xticks(range(len(REGLAS)), REGLAS)
            ax.set_xlabel(etiqueta)
        ejes[0].set_ylabel("Zonas con p ≤ 0,05")
        ejes[1].legend(frameon=False)
        fig.savefig(out / "fig_orden.png", dpi=150)
        plt.close(fig)

        filas = [f for f in mayor if f["regla"] == "R2" and f["region"] == "todas"]
        fig, ax = plt.subplots(figsize=(6.6, 3.9), layout="constrained")
        barras = ax.bar([f["estadistico"] for f in filas], [f["z"] if f["z"] is not None else np.nan for f in filas],
                        color=["#2d7970" if f["orden"] == "mayor" else "#775e99" for f in filas])
        ax.bar_label(barras, fmt="%.2f", padding=3)
        ax.axhline(0, color="#666666", linewidth=0.6)
        ax.margins(y=0.18)
        ax.set_ylabel("z global frente al nulo")
        ax.set_xlabel("Orden mayor (E) y menor (e)")
        fig.savefig(out / "fig_mayor_menor.png", dpi=150)
        plt.close(fig)


def formato_p(p):
    return f"{p:.4g}" if p is not None else "—"


def resumen_consola(ceros, controles, categorias, pot, mayor, ranking, tiempos):
    print("Puruchuco (igual / cercana / distinta / no evaluable)")
    for f in ceros:
        if f["nivel"] == "Puruchuco" and f["quipu_id"] is None:
            print(f'  {f["regla"]}: {f["igual"]} / {f["cercana"]} / {f["distinta"]} / {f["no_evaluable"]}')
        if f["nivel"] == "corpus" and f["regla"] == "R2" and f["region"] == "todas":
            print(f'  R2 verifica {f["n_cuerdas_nuevos_ceros"]} ceros; {f["n_fichas_ganan_grupo"]} fichas ganan un grupo')
    for f in controles:
        if es_principal(f) and f["quipu_id"] in ("QU1001", "QU0131"):
            print(f'  {f["quipu_id"]}: zona {f.get("zona", "—")}; '
                  f'p_tam={formato_p(f.get("p_tam"))}, p_sum={formato_p(f.get("p_sum"))}, '
                  f'E_total={f["E_total"]} (p={formato_p(f["E_total_p"])}), macro={formato_p(f["macro_balance"])}')
    print("Orden de categorías R2 (α = 0,05)")
    for f in categorias:
        if es_principal(f) and f["region"] == "todas" and f["variante"] == "todas" and f["alfa"] == 0.05:
            print(f'  {f["estadistico"]} {f["sentido"]}: {f["observados"]}/{f["n_evaluables"]}; '
                  f'esperados={f["esperados"]:.2f}, p={formato_p(f["p"])}')
    print("Potencia con ruido (sumas entre zonas evaluables)")
    for f in pot:
        if f["nivel"] == "resumen":
            print(f'  ×{f["escala"]} {f["tipo"]}: detectadas {f["n_detectadas"]}/{f["n_anfitrionas"]}, '
                  f'tamaños {f["n_hit_tam"]}/{f["n_eval_tam"]}, sumas {f["n_hit_sum"]}/{f["n_eval_sum"]}')
    print("Orden mayor y menor R2")
    for f in mayor:
        if f["regla"] == "R2" and f["region"] == "todas":
            print(f'  {f["estadistico"]}: {f["observados"]} vs {f["esperados"]:.2f}, '
                  f'z={formato_p(f["z"])}, p={formato_p(f["p"])}')
    print("Top 5 R2")
    for f in top_diez(ranking)[:5]:
        print(f'  {f["puesto"]}. {f["quipu_id"]} [{f["record_index"]}]: p={formato_p(f["p_fisher"])}, '
              f'q={formato_p(f["q"])}, frac_rotas={formato_p(serializar(f["frac_rotas"]))}, '
              f'puesto R3={f["puesto_R3"]}')
    max_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print("Tiempos (s): " + ", ".join(f"{k}={v:.2f}" for k, v in tiempos.items()) + f"; RAM pico={max_rss:.1f} MiB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="199 réplicas por ficha; escribe en out/quick")
    args = parser.parse_args()
    b = 199 if args.quick else 9999
    out = ROOT / "out" / "quick" if args.quick else ROOT / "out"
    out.mkdir(parents=True, exist_ok=True)
    generador = np.random.SeedSequence(2026)
    rng_grupos, rng_potencia = (np.random.default_rng(s) for s in generador.spawn(2))
    t0 = perf_counter()
    fichas, ref = cargar()
    por_id = {(f["quipu_id"], f["record_index"]): f for f in fichas}
    regiones = ("todas", *sorted({f["region"] for f in fichas}))
    cero, ceros_puruchuco = prueba_cero(por_id)
    resumen_cero = ceros_puruchuco + resumen_ceros(fichas, regiones)
    t1 = perf_counter()
    print(f"Corpus: {len(fichas)} fichas; B={b}; cero verificado en {t1 - t0:.2f} s", flush=True)

    zs, macro = [], []
    for f in [*fichas, ref]:
        for fuente, espacio in zip(FUENTES, ("sp", "spacing")):
            sp = f[espacio]
            zs.extend(zonas_ficha(f, fuente, sp))
            macro.extend(macro_ficha(f, regla, fuente, sp) for regla in REGLAS)
    cat = global_categorias([z for z, _ in zs if z["quipu_id"] != "QU1001"], regiones)
    partes_ref = next(partes for z, partes in zs if z["quipu_id"] == "QU1001"
                      and es_principal(z) and z["zona"] == "7–21")
    pot = potencia(fichas, ref, partes_ref, rng_potencia)
    t2 = perf_counter()
    print(f"Zonas, hueco mayor y potencia: {t2 - t1:.2f} s", flush=True)

    grupos, mayor = orden_mayor_menor(fichas, ref, regiones, rng_grupos, b)
    t3 = perf_counter()
    print(f"Permutaciones de grupos y cuerdas: {t3 - t2:.2f} s", flush=True)
    ranking, mejores_zonas = ranking_fichas(grupos, zs, macro)
    controles = resultados_controles(grupos, zs, macro)
    salidas = {
        "cero_puruchuco": cero, "cero_resumen": resumen_cero, "zonas_orden": [z for z, _ in zs],
        "orden_global": cat, "potencia": pot, "grupos_orden": grupos, "orden_mayor_menor": mayor,
        "macro": resumen_macro(macro, regiones) + macro, "ranking": ranking, "controles": controles,
    }
    for nombre, filas in salidas.items():
        escribir_csv(out / (nombre + ".csv"), filas)
    escribir_diagramas(ranking, por_id, grupos, mejores_zonas, out / "diagramas.txt")
    figuras(resumen_cero, cat, mayor, out)
    t4 = perf_counter()
    tiempos = dict(carga_cero=t1 - t0, categorias=t2 - t1, permutaciones=t3 - t2, salidas=t4 - t3, total=t4 - t0)
    resumen_consola(resumen_cero, controles, cat, pot, mayor, ranking, tiempos)


if __name__ == "__main__":
    main()
