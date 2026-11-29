"""Try-10, módulo A. Busca seis unidades y contrasta su composición interna."""
from __future__ import annotations

import argparse
import gc
import os
import resource
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import dataclass, replace
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

# Un proceso y un hilo de BLAS para compartir la máquina con el módulo B.
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import pandas as pd
from numba import njit
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "try-10/out/formato"
CONFIG = {
    "semilla": 2026,
    "B_formato": 999,
    "B_formato_quick": 19,
    "B_composicion": 9_999,
    "B_composicion_quick": 99,
    "B_calibracion": 199,
    "B_potencia": 199,
    "n_calibracion": 100,
    "n_potencia": 100,
    "n_unidades": 6,
    "max_grupos_color": 2,
    "max_cuerdas_sensibilidad": 40,
    "perfil_preregistrado": ("S_ADJ_N1v", "S_ADJ_N3c", "S_UNI_N3c"),
    "min_valores": 6,
    "min_pares": 4,
    "razones": (1, 2, 10),
    "razones_sensibilidad": (1, 2, 5, 10),
    "unidades": tuple(u for u in range(3, 101) if u not in (5, 10, 50, 100)),
    "min_multiplos": 4,
    "redondeos": (1000, 500, 100, 50, 10, 5),
    "ventana_N3c": 25,
    "ventanas_sensibilidad": (20, 30),
    "max_fraccion_inmovil": 0.5,
    "alpha": 0.05,
    "alpha_calibracion_amplio": 0.10,
    "q_fuerte": 0.10,
    "cuantiles": (0.025, 0.975),
    "escalas": ((1, 1), (1, 10), (1, 20), (5, 1)),
    "ruidos": (0.0, 0.2),
    "min_cuerdas_anfitriona": 10,
    "min_solapamiento": 0.8,
    "top": 10,
    "modelo": "QU1001",
    "grupos_modelo": 4,
    "local_modelo": (7, 21),
    "control_columnas": "QU0287",
    "tamanos_control": (20, 18, 18, 20, 20, 15),
    "t_control": 1.0,
    "control_roto": "QU0297",
    "controles": ("QU0287", "QU0297", "QU0288", "QU0292", "QU0290", "QU0291", "QU0131", "QU0067"),
    "controles_santa": tuple(f"QU{i:04d}" for i in range(310, 316)),
    "p_dup": 0.05,
}
REGIONES = {
    "costa_central": (
        "Pachacamac", "Peru, Fundort: Pachacmac", "Huaquerones", "Puruchuco",
        "Armatambo, Huaca San Pedro", "Huaca San Pedro, Armatambo",
        "Armatambo, Lima, Central Coast", "near Lima", "Lima", "Pueblo Libre, Lima, Peru",
        "Huaca Perez, Lima (a.k.a Hda. Infantas and Tambo Inca)", "Chuquitanta",
        "Cajamarquilla", "Cieneguilla, Valle de Lurin", "Maranga, Huaca 1", "La Molina",
        "Marquez", "Chancay, Central Coast", "Huando, Chancay, Peru (Gaffron Collection)",
        "Hda. Huando, Chancay", "Huacho", "Costa Central, Huacho",
        "Huaura Valley, near Lima, on Santa Rosalia Hacienda", "probably Central Coast Late Period",
    ),
    "costa_sur": (
        "Incahuasi", "Ica", "Valle de Ica Hacienda Callango Ocucaje", "Between Ica and Pisco",
        "Paracas", "Hacienda Ullujalla y Callengo", "Atarco", "Ocucaje", "Pisco", "Ica/Pisco",
        "Ullujaya, Ocucaje, Ica", "Rancho San Juan, Ica Valley", "Ica Valley, near Callango",
        "Costa Sur", "Valle de Pisco", "La puntilla, between Paracas and Pisco", "Tambo Colorado",
        "Nazca", "Santa Clara, Nazca", "Monte de Cacatilla, Valle de Nazca",
        "Hacienda Copara, Nazca", "Acari",
    ),
    "costa_norte": ("Santa",),
    "extremo_sur": ("Playa Miller #6, Arica, Chile", "Lluta Valley", "Región Sur, Quillagua, Valle de Loa"),
    "sierra": ("Leymebamba", "Cuzco"),
    "desconocido": ("", "Peru", "Aankoop", "Donation from the collection Belli",
                    "Mollepampa", "foothills of Cerro Solar"),
}
REGION_POR_PROCEDENCIA = {p: r for r, nombres in REGIONES.items() for p in nombres}
TIPOS = ("F-COL", "F-ESP")
NULOS_FORMATO = (("F-COL", "N-tramo"), ("F-ESP", "N-hueco"), ("F-COL", "N-tramo-g"))
ESTADISTICOS = ("S_ADJ", "S_UNI")
NULOS_ORIGINALES = ("N1v", "N3c")
NULOS = (*NULOS_ORIGINALES, "N1g")
COMBOS = tuple(f"{stat}_{null}" for stat in ESTADISTICOS for null in NULOS)
COMBOS_ORIGINALES = tuple(c for c in COMBOS if not c.endswith("N1g"))
N_UNIDADES = CONFIG["n_unidades"]
MIN_MULTIPLOS = CONFIG["min_multiplos"]
UNIDADES = np.array(CONFIG["unidades"], dtype=np.int64)
COMPARACIONES = (
    ("try-1-m · filtro", "try-1-m/out/hallazgos.csv", None, None),
    ("try-2-m · composición", "try-2-m/out/puntajes.csv", None, None),
    ("try-6 · 2 + 4", "try-6/out/hallazgos.csv", None, None),
    ("try-3 · q_bh ≤ 0,10", "try-3/out/ranking.csv", "q_bh", 0.10),
    ("try-9 · p_U ≤ 0,10", "try-9/out/totales/perfiles.csv", "p_U", 0.10),
)


@dataclass(frozen=True)
class Ficha:
    quipu_id: str
    record_index: int
    alias: str
    museum: str
    provenance: str
    orden: np.ndarray
    valores: np.ndarray
    colores: np.ndarray
    codigos_color: tuple[str, ...]
    cortes: np.ndarray          # Límites de los grupos en índices de cuerda, incluido el fin.
    grupos_conocidos: np.ndarray
    huecos: np.ndarray          # Uno por grupo, incluido el posterior al último.

    @property
    def clave(self):
        return self.quipu_id, self.record_index

    @property
    def region(self):
        return REGION_POR_PROCEDENCIA.get(self.provenance, "desconocido")

    def limites_grupos_conocidos(self):
        for i in np.flatnonzero(self.grupos_conocidos):
            yield self.cortes[i], self.cortes[i + 1]

    def metadata(self):
        return dict(quipu_id=self.quipu_id, record_index=self.record_index,
                    alias=self.alias, museum=self.museum, provenance=self.provenance,
                    region=self.region, control=self.quipu_id in (*CONFIG["controles"], CONFIG["modelo"]))


@dataclass(frozen=True)
class Bloque:
    tipo: str
    cortes: tuple[int, ...]     # Partición completa de las 6 unidades, con fin exclusivo.
    grupo_ini: int
    grupo_fin: int              # Fin exclusivo.
    umbral: float = np.nan

    @property
    def inicio(self):
        return self.cortes[0]

    @property
    def fin(self):
        return self.cortes[-1]

    @property
    def tamanos(self):
        return tuple(b - a for a, b in zip(self.cortes, self.cortes[1:]))


def leer_fichas(edicion):
    ruta = ROOT / f"data/{edicion}/quipus.sqlite"
    with closing(sqlite3.connect(ruta.as_uri() + "?mode=ro", uri=True)) as conn:
        if edicion == "huanuco":
            # La vista es la fuente de los grupos y sus huecos ilustrativos.
            grupos = """JOIN model_group_spacing AS g ON g.quipu_id = c.quipu_id
                        AND c.recorded_order BETWEEN g.first_order AND g.last_order"""
            columnas = "g.model_group, g.group_spacing_cm"
            filtro, params = "g.model_group <= ?", (CONFIG["grupos_modelo"],)
        else:
            grupos = ""
            columnas = "c.okr_group_id, c.group_spacing_cm"
            filtro, params = "c.quipu_id <> ?", (CONFIG["modelo"],)
        filas = conn.execute(f"""
            SELECT c.quipu_id, c.record_index, q.alias, q.museum, q.provenance,
                   c.recorded_order, CASE WHEN c.value_status = 'available' THEN c.total_value END,
                   c.color_pattern, {columnas}
            FROM cord AS c JOIN quipu AS q USING (quipu_id)
            {grupos}
            WHERE c.okr_level = 1 AND {filtro}
            ORDER BY c.quipu_id, c.record_index, c.recorded_order, c.cord_id
        """, params)
        for clave, partes in groupby(filas, key=lambda fila: fila[:5]):
            uid, ri, alias, museo, procedencia = clave
            orden, valores, colores, grupos_id, huecos_cuerda = zip(*(f[5:] for f in partes))
            codigos = ("", *sorted(set(c for c in colores if c)))
            codificar = {c: i for i, c in enumerate(codigos)}
            ids = [g if g is not None and g > 0 else 0 for g in grupos_id]
            cortes = [0, *(i for i in range(1, len(ids)) if ids[i - 1] != ids[i]), len(ids)]
            conocidos = np.array([ids[i] > 0 for i in cortes[:-1]])
            huecos = np.array([huecos_cuerda[i] for i in cortes[:-1]], dtype=float)
            huecos[~conocidos] = np.nan
            yield Ficha(uid, ri, alias or "", museo or "", procedencia or "", np.array(orden),
                        np.array(valores, dtype=float), np.array([codificar[c or ""] for c in colores]),
                        codigos, np.array(cortes), conocidos, huecos)


@njit
def buscar_color(colores, cortes, conocidos, max_grupos):
    """Devuelve los límites de las rachas recortadas a ventanas de grupos completos."""
    racha = np.empty(len(colores), dtype=np.int64)
    inicios = np.empty(len(colores), dtype=np.int64)
    faltantes = np.zeros(len(colores) + 1, dtype=np.int64)
    actual = -1
    for i, color in enumerate(colores):
        if i == 0 or color != colores[i - 1]:
            actual += 1
            inicios[actual] = i
        racha[i] = actual
        faltantes[i + 1] = faltantes[i] + (color == 0)

    bloques = []
    evaluables = 0
    n_grupos = len(conocidos)
    for g in range(n_grupos):
        if not conocidos[g]:
            continue
        a = cortes[g]
        for k in range(1, min(max_grupos, n_grupos - g) + 1):
            if not conocidos[g + k - 1]:
                break
            b = cortes[g + k]
            if b - a < N_UNIDADES or faltantes[b] != faltantes[a]:
                continue
            evaluables += 1
            ra = racha[a]
            if racha[b - 1] - ra != N_UNIDADES - 1:
                continue
            if all_alternos(colores, inicios, ra, a):
                bloques.append((a, inicios[ra + 1], inicios[ra + 2], inicios[ra + 3],
                                inicios[ra + 4], inicios[ra + 5], b, g, g + k))
    return bloques, evaluables


@njit
def all_alternos(colores, inicios, ra, a):
    primero, segundo = colores[a], colores[inicios[ra + 1]]
    for i in range(2, N_UNIDADES):
        esperado = primero if i % 2 == 0 else segundo
        if colores[inicios[ra + i]] != esperado:
            return False
    return True


@njit
def buscar_espacio(cortes, conocidos, huecos):
    """Enumera particiones jerárquicas de seis unidades con ambos límites más amplios."""
    n = len(huecos)
    # h[i] es el hueco antes del grupo i. Los extremos de ficha son límites abiertos.
    h = np.full(n + 1, np.nan)
    h[0], h[n] = np.inf, np.inf
    for i in range(1, n):
        if conocidos[i - 1] and conocidos[i]:
            h[i] = huecos[i - 1]

    # Una racha potencial debe poder elegir seis grupos con 7 límites medidos o de ficha.
    racha, evaluable = 0, False
    for i in range(n + 1):
        racha = 0 if np.isnan(h[i]) else racha + 1
        evaluable |= racha >= N_UNIDADES + 1

    bloques = []
    if not evaluable:
        return bloques, evaluable

    limites = np.empty(n + 1, dtype=np.int64)
    internos = h[1:n]
    for t in np.unique(internos[np.isfinite(internos)]):
        cantidad = 0
        for i in range(n + 1):
            if np.isnan(h[i]) or h[i] >= t:
                limites[cantidad] = i
                cantidad += 1
        for j in range(cantidad - N_UNIDADES):
            g, fin = limites[j], limites[j + N_UNIDADES]
            menor, mayor = np.inf, -np.inf
            for k in range(1, N_UNIDADES):
                hueco = h[limites[j + k]]
                if np.isnan(hueco):
                    menor = np.nan
                    break
                menor = min(menor, hueco)
                mayor = max(mayor, hueco)
            # La misma partición puede existir en varios umbrales. El menor de sus
            # cinco separadores internos es su máximo umbral válido y la emite una vez.
            if t == menor and h[g] > mayor and h[fin] > mayor:
                bloques.append((cortes[g], cortes[limites[j + 1]], cortes[limites[j + 2]],
                                cortes[limites[j + 3]], cortes[limites[j + 4]],
                                cortes[limites[j + 5]], cortes[fin], g, fin, t))
    return bloques, evaluable


def buscar_bloques(ficha, max_grupos):
    colores, ventanas = buscar_color(ficha.colores, ficha.cortes, ficha.grupos_conocidos, max_grupos)
    espacios, espacio_evaluable = buscar_espacio(ficha.cortes, ficha.grupos_conocidos, ficha.huecos)
    bloques = [Bloque("F-COL", fila[:7], *fila[7:]) for fila in colores]
    bloques.extend(Bloque("F-ESP", fila[:7], *fila[7:]) for fila in espacios)
    return sorted(bloques, key=lambda b: (b.inicio, b.fin, b.tipo, b.cortes)), ventanas, espacio_evaluable


def rng_para(etapa, indice=0):
    return np.random.default_rng(np.random.SeedSequence([CONFIG["semilla"], etapa, indice]))


def preparar_tramos(colores, grupos=None):
    """Prepara rachas completas o recortadas a los límites de grupo."""
    cambios = np.r_[0, np.flatnonzero(colores[1:] != colores[:-1]) + 1, len(colores)]
    grupos = np.asarray(((0, len(colores)),) if grupos is None else grupos,
                        dtype=np.int64).reshape(-1, 2)
    cambios = np.union1d(cambios, grupos)
    codigos = colores[cambios[:-1]]
    tramos = []
    for a, e in np.searchsorted(cambios, grupos):
        for conocido, indices in groupby(range(a, e), key=lambda i: codigos[i] != 0):
            tramo = np.fromiter(indices, dtype=np.int64)
            if conocido and len(tramo) > 1:
                tramos.append(tramo)
    return codigos, np.diff(cambios), tramos


def permutar_tramos(plan, rng):
    codigos, tamanos, tramos = plan
    orden = np.arange(len(tamanos))
    for tramo in tramos:
        orden[tramo] = rng.permutation(tramo)
    # Al expandir los tramos, buscar_color vuelve a fusionar los vecinos del mismo código.
    return np.repeat(codigos[orden], tamanos[orden])


def nulo_formato(ficha, B, indice, ventanas, espacio_evaluable):
    rng = rng_para(1, indice)
    rng_grupo = rng_para(101, indice)
    cuentas = np.zeros((len(NULOS_FORMATO), B), dtype=np.int32)
    huecos = ficha.huecos.copy()
    medidos = np.isfinite(huecos)
    originales = huecos[medidos]
    n_colores = np.unique(ficha.colores[ficha.colores != 0]).size
    if ventanas and n_colores >= 2:
        plan = preparar_tramos(ficha.colores)
        plan_grupo = preparar_tramos(ficha.colores, tuple(ficha.limites_grupos_conocidos()))
        if not plan_grupo[2]:
            bloques, _ = buscar_color(ficha.colores, ficha.cortes, ficha.grupos_conocidos,
                                      CONFIG["max_grupos_color"])
            cuentas[2] = len(bloques)
    for r in range(B):
        if ventanas and n_colores >= 2:
            colores = permutar_tramos(plan, rng)
            bloques, _ = buscar_color(colores, ficha.cortes, ficha.grupos_conocidos,
                                      CONFIG["max_grupos_color"])
            cuentas[0, r] = len(bloques)
            if plan_grupo[2]:
                colores = permutar_tramos(plan_grupo, rng_grupo)
                bloques, _ = buscar_color(colores, ficha.cortes, ficha.grupos_conocidos,
                                          CONFIG["max_grupos_color"])
                cuentas[2, r] = len(bloques)
        if espacio_evaluable:
            huecos[medidos] = rng.permutation(originales)
            bloques, _ = buscar_espacio(ficha.cortes, ficha.grupos_conocidos, huecos)
            cuentas[1, r] = len(bloques)
    return cuentas


def limites_redondeo(valores, amplitud):
    base = np.ones(len(valores), dtype=np.int64)
    for r in reversed(CONFIG["redondeos"]):
        base[valores % r == 0] = r
    bajo = np.maximum(1, ((100 - amplitud) * valores + 100 * base - 1) // (100 * base))
    alto = (100 + amplitud) * valores // (100 * base)
    return base, bajo, alto


def simular_valores(valores, nulo, B, rng, amplitud, grupos=()):
    replicas = np.broadcast_to(valores, (B, len(valores))).copy()
    if nulo in ("N1v", "N1g"):
        tramos = ((0, len(valores)),) if nulo == "N1v" else grupos
        for a, e in tramos:
            conocidos = a + np.flatnonzero(np.isfinite(valores[a:e]))
            if len(conocidos) > 1:
                replicas[:, conocidos] = rng.permuted(replicas[:, conocidos], axis=1)
    else:
        positivos = valores >= 1
        if positivos.any():
            base, bajo, alto = limites_redondeo(valores[positivos].astype(np.int64), amplitud)
            replicas[:, positivos] = base * rng.integers(bajo, alto + 1, size=(B, len(base)))
    return replicas


@njit
def tabla_divisores(maximo, unidades):
    """Lista compacta de índices de unidades divisoras para cada valor entero positivo."""
    offsets = np.zeros(maximo + 2, dtype=np.int64)
    for u in unidades:
        for v in range(u, maximo + 1, u):
            offsets[v + 1] += 1
    offsets = np.cumsum(offsets)
    destinos = offsets[:-1].copy()
    indices = np.empty(offsets[-1], dtype=np.int16)
    for i, u in enumerate(unidades):
        for v in range(u, maximo + 1, u):
            indices[destinos[v]] = i
            destinos[v] += 1
    return offsets, indices


@njit
def estadisticos(replicas, intervalos, razones, unidades, offsets, divisores):
    n = len(replicas)
    m = len(intervalos)
    adj = np.zeros((n, m))
    uni = np.zeros((n, m))
    mejor_unidad = np.zeros((n, m), dtype=np.int64)
    for r in range(n):
        for b in range(m):
            a, e = intervalos[b]
            anterior, positivos = 0, 0
            conteos = np.zeros(len(unidades), dtype=np.int64)
            for i in range(a, e):
                v = replicas[r, i]
                if not v >= 1:      # Incluye NaN, sin usarlo en ningún conteo.
                    anterior = 0
                    continue
                actual = int(v)
                positivos += 1
                if anterior:
                    for razon in razones:
                        if actual == razon * anterior or anterior == razon * actual:
                            adj[r, b] += 1
                            break
                anterior = actual
                for j in range(offsets[actual], offsets[actual + 1]):
                    conteos[divisores[j]] += 1
            max_conteo = MIN_MULTIPLOS - 1
            for i, conteo in enumerate(conteos):
                if conteo >= MIN_MULTIPLOS and conteo >= max_conteo:
                    max_conteo = conteo
                    mejor_unidad[r, b] = unidades[i]
            if mejor_unidad[r, b]:
                uni[r, b] = max_conteo / positivos
    return adj, uni, mejor_unidad


def max_t(real, nulos, admisibles):
    sd = np.std(nulos, axis=0)
    utilizables = admisibles & (sd > 0) & (np.ptp(nulos, axis=0) > 0)
    if not utilizables.any():
        return np.nan, None
    indices = np.flatnonzero(utilizables)
    sd = sd[indices]
    nulos = nulos[:, indices]
    media = nulos.mean(axis=0)
    observado = (real[indices] - media) / sd
    replica = ((nulos - media) / sd).max(axis=1)
    mejor = observado.argmax()
    p = (1 + np.count_nonzero(replica >= observado[mejor] - 1e-12)) / (len(replica) + 1)
    return p, int(indices[mejor])


@dataclass
class Composicion:
    n_positivos: np.ndarray
    n_pares: np.ndarray
    evaluable: np.ndarray
    inmoviles: np.ndarray
    poco_informativo: np.ndarray
    adj: np.ndarray
    uni: np.ndarray
    u: np.ndarray
    p: dict
    mejores: dict
    nulos_adj: dict


def composicion(valores, bloques, B, etapayficha, divisores, razones, amplitud,
                nulos=NULOS_ORIGINALES, guardar_nulos=False, grupos=()):
    intervalos = np.array([(b.inicio, b.fin) for b in bloques], dtype=np.int64).reshape(-1, 2)
    pos = valores >= 1
    parejas = pos[:-1] & pos[1:]
    conteos = np.array([(pos[a:e].sum(), parejas[a:e - 1].sum()) for a, e in intervalos],
                       dtype=np.int64).reshape(-1, 2)
    evaluable = (conteos[:, 0] >= CONFIG["min_valores"]) & (conteos[:, 1] >= CONFIG["min_pares"])
    inmovil = np.zeros(len(valores), dtype=np.int64)
    _, bajo, alto = limites_redondeo(valores[pos].astype(np.int64), amplitud)
    inmovil[pos] = bajo == alto
    numero_inmovil = np.array([inmovil[a:e].sum() for a, e in intervalos], dtype=np.int64)
    poco = numero_inmovil > CONFIG["max_fraccion_inmovil"] * conteos[:, 0]

    intervalos_validos = intervalos[evaluable]
    razones = np.asarray(razones)
    reales = estadisticos(valores[None, :], intervalos_validos, razones, UNIDADES, *divisores)
    adj, uni, u = (np.full(len(bloques), np.nan) for _ in range(3))
    adj[evaluable], uni[evaluable], u[evaluable] = (r[0] for r in reales)
    res = Composicion(conteos[:, 0], conteos[:, 1], evaluable, numero_inmovil, poco, adj, uni, u,
                      dict.fromkeys(COMBOS, np.nan), dict.fromkeys(COMBOS), {})
    if not evaluable.any():
        return res

    etapa, indice = etapayficha
    originales = np.flatnonzero(evaluable)
    for nulo in nulos:
        admisibles = ~poco[evaluable] if nulo == "N3c" else np.ones(len(originales), dtype=bool)
        if not admisibles.any():
            continue
        rng = rng_para(2 * etapa + {"N1v": 0, "N3c": 1, "N1g": 100}[nulo], indice)
        replicas = simular_valores(valores, nulo, B, rng, amplitud, grupos)
        simulados = estadisticos(replicas, intervalos_validos, razones, UNIDADES, *divisores)
        del replicas
        for stat, real, sim in zip(ESTADISTICOS, reales, simulados):
            nombre = f"{stat}_{nulo}"
            p, i = max_t(real[0], sim, admisibles)
            res.p[nombre] = p
            if i is not None:
                res.mejores[nombre] = int(originales[i])
        if guardar_nulos:
            res.nulos_adj[nulo] = (originales, simulados[0])
    return res


def fmt(valor):
    if valor is None or pd.isna(valor):
        return "—"
    return f"{valor:.4g}".replace(".", ",") if isinstance(valor, (float, np.floating)) else str(valor)


def etiqueta(clave):
    uid, ri = clave
    return uid if ri == 1 else f"{uid}/{ri}"


def tabla(columnas, filas):
    return ["| " + " | ".join(columnas) + " |", "| " + " | ".join("---" for _ in columnas) + " |",
            *("| " + " | ".join(fmt(v).replace("|", "&#124;") for v in fila) + " |" for fila in filas)]


def csv_salida(out, nombre, filas, columnas=None):
    pd.DataFrame(filas, columns=columnas).to_csv(out / f"{nombre}.csv", index=False)


def md_salida(ruta, lineas):
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def detalle_bloque(ficha, bloque, i, res, repetido, razones):
    a, e = bloque.inicio, bloque.fin
    g = bloque.grupo_ini
    valores = ficha.valores[a:e]
    anterior = ficha.huecos[g - 1] if g and ficha.grupos_conocidos[g - 1] else np.nan
    medidos = ficha.huecos[np.isfinite(ficha.huecos)]
    internos = ficha.huecos[g:bloque.grupo_fin - 1]
    espacio_mayor = None
    if np.isfinite(anterior) and np.isfinite(internos).all():
        espacio_mayor = bool(anterior > np.median(medidos) and np.all(anterior > internos))
    dos_mas_cuatro = False
    if bloque.tipo == "F-COL" and bloque.grupo_fin - g == 2:
        dos_mas_cuatro = bool(bloque.cortes[2] == ficha.cortes[g + 1])
    pares = []
    for j in range(a, e - 1):
        x, y = sorted(ficha.valores[j:j + 2])
        if x >= 1 and any(y == r * x for r in razones):
            pares.append(f"{ficha.orden[j]}–{ficha.orden[j+1]} ({int(y)}:{int(x)})")
    paleta = [ficha.codigos_color[c] or "?" for c in ficha.colores[a:e]]
    tamanos = "–".join(str(t) for t in bloque.tamanos)
    return {**ficha.metadata(), "bloque": i + 1, "tipo": bloque.tipo,
            "cuerda_inicio": ficha.orden[a], "cuerda_fin": ficha.orden[e - 1],
            "indice_inicio": a + 1, "indice_fin": e, "grupo_inicio": g + 1,
            "grupo_fin": bloque.grupo_fin, "umbral_cm": bloque.umbral, "tamaños": tamanos,
            "tamaños_iguales": len(set(bloque.tamanos)) == 1, "repetido": repetido,
            "es_2mas4": dos_mas_cuatro, "n_conocidos": np.isfinite(valores).sum(),
            "faltantes": np.isnan(valores).sum(), "incompleto": np.isnan(valores).any(),
            "espacio_mayor_antes": espacio_mayor, "hueco_anterior_cm": anterior,
            "evaluable": res.evaluable[i], "n_positivos": res.n_positivos[i],
            "n_pares_evaluables": res.n_pares[i], "N3c_inmoviles": res.inmoviles[i],
            "N3c_poco_informativo": res.poco_informativo[i],
            "S_ADJ": res.adj[i], "S_UNI": res.uni[i], "u": res.u[i] or np.nan,
            "pares": " · ".join(pares), "valores": " · ".join(
                "?" if np.isnan(v) else str(int(v)) for v in valores),
            "colores": " · ".join(paleta)}


def detalles(ficha, bloques, res, razones):
    ocurrencias = defaultdict(set)
    for bloque in bloques:
        ocurrencias[bloque.tamanos].add((bloque.inicio, bloque.fin))
    return [detalle_bloque(ficha, b, i, res, len(ocurrencias[b.tamanos]) > 1, razones)
            for i, b in enumerate(bloques)]


def benjamini_hochberg(p):
    indices = np.flatnonzero(np.isfinite(p))
    orden = indices[np.argsort(p[indices])]
    m = len(orden)
    q = np.full(len(p), np.nan)
    if m:
        corregidos = p[orden] * m / np.arange(1, m + 1)
        q[orden] = np.minimum(1, np.minimum.accumulate(corregidos[::-1])[::-1])
    return q


def fila_perfil(ficha, bloques, res, perfil, ventanas, espacio, numeros_bloque=None):
    combos = [c for c in perfil if np.isfinite(res.p[c])]
    # El bloque ilustrado es el máximo z de la combinación de menor p de ficha.
    ganador = min(combos, key=res.p.get) if combos else None
    mejor = res.mejores[ganador] if ganador else None
    bloque = bloques[mejor] if mejor is not None else None
    numeros = range(1, len(bloques) + 1) if numeros_bloque is None else numeros_bloque
    return {**ficha.metadata(), "n_cuerdas": len(ficha.valores),
            "n_faltantes": np.isnan(ficha.valores).sum(), "n_grupos": ficha.grupos_conocidos.sum(),
            "n_F_COL": sum(b.tipo == "F-COL" for b in bloques),
            "n_F_ESP": sum(b.tipo == "F-ESP" for b in bloques),
            "n_ventanas_F_COL_evaluables": ventanas, "F_ESP_evaluable": espacio,
            "evaluable": bool(res.evaluable.any()), "n_bloques_evaluables": res.evaluable.sum(),
            "n_bloques_N3c_poco_informativos": np.count_nonzero(res.evaluable & res.poco_informativo),
            "N3c_poco_informativo": bool(np.any(res.evaluable & res.poco_informativo)),
            "n_combos": len(combos), "combo_mejor_bloque": ganador,
            "mejor_bloque": numeros[mejor] if bloque else None,
            "n_cuerdas_bloque": bloque.fin - bloque.inicio if bloque else None,
            "tipo_mejor_bloque": bloque.tipo if bloque else None,
            "faltantes_mejor_bloque": np.isnan(ficha.valores[bloque.inicio:bloque.fin]).sum() if bloque else None,
            "robusto_N1g": bool(res.p["S_ADJ_N1g"] <= CONFIG["alpha"]),
            "S_ADJ": np.max(res.adj[res.evaluable], initial=-np.inf) if res.evaluable.any() else np.nan,
            "S_UNI": np.max(res.uni[res.evaluable], initial=-np.inf) if res.evaluable.any() else np.nan,
            "score": float(-np.log10([res.p[c] for c in combos]).mean()) if combos else np.nan,
            **{f"p_{c}": res.p[c] for c in COMBOS},
            **{f"bloque_{c}": numeros[res.mejores[c]] if res.mejores[c] is not None else None for c in COMBOS}}


def ubicar(filas, objetivo=False):
    sufijo = "_objetivo" if objetivo else ""
    return {(fila[f"quipu_id{sufijo}"], int(fila[f"record_index{sufijo}"])) for fila in filas}


def leer_resultados(ruta, columna=None, limite=None):
    tabla_csv = pd.read_csv(ruta, encoding="utf-8-sig")
    if columna is not None:
        tabla_csv = tabla_csv[tabla_csv[columna] <= limite]
    return tabla_csv.to_dict("records")


def cruces_previos():
    fuentes = {nombre: ubicar(leer_resultados(ROOT / archivo, columna, limite))
               for nombre, archivo, columna, limite in COMPARACIONES}
    fuentes["try-6 · selección"] = ubicar(
        f for f in leer_resultados(ROOT / "try-6/out/hallazgos.csv") if f["seleccionado"]
    )
    duplicados = defaultdict(set)
    hits_todos = set()
    for archivo in sorted((ROOT / "try-9/out/bloques").glob("hits_*.csv")):
        filas = leer_resultados(archivo, "p_hit", CONFIG["p_dup"])
        hits = ubicar(filas) | ubicar(filas, objetivo=True)
        fuentes[f"try-9 · {archivo.stem} (p_hit ≤ 0,05)"] = hits
        hits_todos |= hits
        if archivo.stem != "hits_dup":
            continue
        for f in filas:
            a, b = (f["quipu_id"], int(f["record_index"])), (
                f["quipu_id_objetivo"], int(f["record_index_objetivo"]))
            if a != b:
                duplicados[a].add(b)
                duplicados[b].add(a)
    fuentes["try-9 · cualquier hit (p_hit ≤ 0,05)"] = hits_todos
    return fuentes, duplicados


def ranking(filas, perfil, duplicados):
    df = pd.DataFrame(filas)
    for c in COMBOS:
        df[f"q_{c}"] = benjamini_hochberg(df[f"p_{c}"].to_numpy())
    if perfil:
        p = df[[f"p_{c}" for c in perfil]]
        q = df[[f"q_{c}" for c in perfil]]
        df["candidato_fuerte"] = ((df["n_combos"] > 0) & (q <= CONFIG["q_fuerte"]).any(axis=1)
                                  & ((p <= CONFIG["alpha"]) | p.isna()).all(axis=1))
    else:
        df["candidato_fuerte"] = False
    df["duplicado_de"] = [" · ".join(map(etiqueta, sorted(duplicados.get(c, ())))) for c in
                          zip(df["quipu_id"], df["record_index"])]
    return df.sort_values(["score", "n_combos", "quipu_id", "record_index"],
                          ascending=[False, False, True, True], ignore_index=True)


def resumen_formato(fichas, reales, nulos, cobertura):
    salida = []
    regiones = np.array([f.region for f in fichas])
    for region in ("total", *REGIONES):
        ix = np.ones(len(fichas), dtype=bool) if region == "total" else regiones == region
        for j, (tipo, nulo) in enumerate(NULOS_FORMATO):
            i = TIPOS.index(tipo)
            for metric, observado, sim in (("bloques", reales[ix, i], nulos[ix, j]),
                                            ("fichas", reales[ix, i] > 0, nulos[ix, j] > 0)):
                real = observado.sum()
                replica = sim.sum(axis=0)
                inferior, superior = np.quantile(replica, CONFIG["cuantiles"])
                salida.append(dict(region=region, tipo=tipo, nulo=nulo, metrica=metric, n_fichas=int(ix.sum()),
                                   n_evaluables=int(cobertura[ix, i].sum()), real=real,
                                   media_nula=replica.mean(), ic95_inf=inferior, ic95_sup=superior,
                                   p_superior=(1 + (replica >= real).sum()) / (len(replica) + 1),
                                   p_inferior=(1 + (replica <= real).sum()) / (len(replica) + 1),
                                   B=len(replica)))
    return salida


def componentes(duplicados):
    visitados = set()
    for clave in sorted(duplicados):
        if clave in visitados:
            continue
        grupo, pendientes = set(), [clave]
        while pendientes:
            actual = pendientes.pop()
            if actual in grupo:
                continue
            grupo.add(actual)
            pendientes.extend(duplicados[actual] - grupo)
        visitados.update(grupo)
        yield grupo


def test_global(df, perfil, duplicados):
    salida = []
    grupos = list(componentes(duplicados))
    for c in COMBOS:
        pcol = f"p_{c}"
        disponibles = df[df[pcol].notna()]
        p_por_ficha = dict(zip(zip(disponibles["quipu_id"], disponibles["record_index"]), disponibles[pcol]))
        restantes = set(p_por_ficha)
        for grupo in grupos:
            medidos = grupo & restantes
            if medidos:
                conservado = min(medidos, key=lambda k: (p_por_ficha[k], k))
                restantes.difference_update(medidos - {conservado})
        for region in ("total", *REGIONES):
            region_df = disponibles if region == "total" else disponibles[disponibles["region"] == region]
            seleccion = [p_por_ficha[k] for k in zip(region_df["quipu_id"], region_df["record_index"])
                         if k in restantes]
            significativo = sum(p <= CONFIG["alpha"] for p in seleccion)
            n = len(seleccion)
            p = binomtest(significativo, n, CONFIG["alpha"], alternative="greater").pvalue if n else np.nan
            salida.append(dict(combo=c, perfil=c in perfil, region=region, evaluables=n,
                               duplicados_omitidos=len(region_df) - n, p_le_005=significativo,
                               esperados=n * CONFIG["alpha"], p_binomial=p))
    return salida


def calibracion(fichas, geometria, n, B, divisores):
    rng = rng_para(10)
    rng_grupos = rng_para(110)
    # El pool se fija por formato y cobertura; el p observado nunca selecciona fichas.
    pool = [i for i, (bloques, _, _) in enumerate(geometria) if bloques]
    pruebas = {nulo: [] for nulo in ("N1v", "N1g")}
    if pool:
        for j, i in enumerate(rng.choice(pool, size=n, replace=n > len(pool))):
            ficha = fichas[i]
            grupos = tuple(ficha.limites_grupos_conocidos())
            for nulo, rng_pseudo in (("N1v", rng), ("N1g", rng_grupos)):
                pseudo = simular_valores(ficha.valores, nulo, 1, rng_pseudo,
                                         CONFIG["ventana_N3c"], grupos)[0]
                res = composicion(pseudo, geometria[i][0], B, (11, j), divisores, CONFIG["razones"],
                                  CONFIG["ventana_N3c"], nulos=(nulo,), grupos=grupos)
                pruebas[nulo].append(res.p)
    salida = []
    for nulo, ps_nulo in pruebas.items():
        for stat in ESTADISTICOS:
            combo = f"{stat}_{nulo}"
            ps = [p[combo] for p in ps_nulo if np.isfinite(p[combo])]
            k = sum(p <= CONFIG["alpha"] for p in ps)
            k10 = sum(p <= CONFIG["alpha_calibracion_amplio"] for p in ps)
            ic = binomtest(k, len(ps)).proportion_ci() if ps else None
            salida.append(dict(combo=combo, fichas_pool=len(pool), n_muestras=len(ps_nulo),
                               n_evaluables=len(ps), p_le_005=k, tasa=k / len(ps) if ps else np.nan,
                               p_le_010=k10, tasa_le_010=k10 / len(ps) if ps else np.nan,
                               media_p=np.mean(ps) if ps else np.nan,
                               ic95_inf=ic.low if ic else np.nan, ic95_sup=ic.high if ic else np.nan, B=B))
    return salida


def preparar_insercion(ficha, rng, largo):
    frecuencias = Counter(int(c) for c in ficha.colores if c)
    paleta = sorted(frecuencias, key=lambda c: (-frecuencias[c], ficha.codigos_color[c]))
    fronteras = np.flatnonzero(ficha.grupos_conocidos[:-1] & ficha.grupos_conocidos[1:]) + 1
    medidos = ficha.huecos[np.isfinite(ficha.huecos)]
    if len(paleta) < 2 or not len(fronteras) or not len(medidos):
        return None
    conocidos = ficha.valores[np.isfinite(ficha.valores)]
    g = rng.choice(fronteras)
    ruido = rng.random(largo)
    reemplazos = rng.choice(conocidos, size=largo) if len(conocidos) else None
    return g, paleta[:2], np.median(medidos), ruido, reemplazos, rng.permutation(largo)


def insertar(ficha, g, coloreado, valores, tam_primero, hueco):
    i = ficha.cortes[g]
    largo = len(valores)
    return replace(ficha, valores=np.r_[ficha.valores[:i], valores, ficha.valores[i:]],
                   colores=np.r_[ficha.colores[:i], coloreado, ficha.colores[i:]],
                   orden=np.arange(1, len(ficha.valores) + largo + 1),
                   cortes=np.r_[ficha.cortes[:g], i, i + tam_primero, ficha.cortes[g:] + largo],
                   huecos=np.r_[ficha.huecos[:g], hueco, hueco, ficha.huecos[g:]],
                   grupos_conocidos=np.r_[ficha.grupos_conocidos[:g], True, True, ficha.grupos_conocidos[g:]])


def potencia(fichas, geometria, modelo, perfil, B, n, divisores):
    rng = rng_para(20)
    pool = [i for i, f in enumerate(fichas) if len(f.valores) >= CONFIG["min_cuerdas_anfitriona"]]
    muestra = rng.choice(pool, size=min(n, len(pool)), replace=False)
    a, e = CONFIG["local_modelo"]
    local = (modelo.orden >= a) & (modelo.orden <= e)
    valores = modelo.valores[local].astype(np.int64)
    colores = modelo.colores[local]
    tam_primero = int(modelo.cortes[-2] - np.flatnonzero(local)[0])
    condiciones = [(escala, ruido, tipo) for escala in CONFIG["escalas"] for ruido in CONFIG["ruidos"]
                   for tipo in ("real", "señuelo")]
    conteos = {cond: Counter() for cond in condiciones}
    base = Counter()
    nulos = tuple(nulo for nulo in NULOS if any(c.endswith(nulo) for c in perfil))

    def contar(conteo, res, coincidentes):
        for c in perfil:
            p = res.p[c]
            if np.isfinite(p):
                conteo[c, "evaluadas"] += 1
                if p <= CONFIG["alpha"]:
                    conteo[c, "significativas"] += 1
                    conteo[c, "significativas_solapadas"] += res.mejores[c] in coincidentes

    for j, i in enumerate(muestra):
        anfitriona = fichas[i]
        bloques = geometria[i][0]
        res = composicion(anfitriona.valores, bloques, B, (21, j), divisores, CONFIG["razones"],
                          CONFIG["ventana_N3c"], nulos=nulos)
        base["formato"] += any(b.tipo == "F-COL" for b in bloques)
        contar(base, res, set())
        plan = preparar_insercion(anfitriona, rng, len(valores))
        if plan is None:
            continue
        g, paleta, hueco, ruido_azar, reemplazos, orden = plan
        colocacion = anfitriona.cortes[g]
        coloreado = np.where(colores == colores[0], paleta[0], paleta[1])
        for k, cond in enumerate(condiciones):
            (numerador, denominador), ruido, tipo = cond
            if ruido and reemplazos is None:
                continue
            v = (valores * numerador // denominador).astype(float)
            if ruido:
                v = np.where(ruido_azar < ruido, reemplazos, v)
            if tipo == "señuelo":
                v = v[orden]
            sintetica = insertar(anfitriona, g, coloreado, v, tam_primero, hueco)
            bloques_sin = buscar_bloques(sintetica, CONFIG["max_grupos_color"])[0]
            coincidentes = {b for b, x in enumerate(bloques_sin) if x.tipo == "F-COL" and
                            min(colocacion + len(v), x.fin) - max(colocacion, x.inicio)
                            >= CONFIG["min_solapamiento"] * len(v)}
            cta = conteos[cond]
            cta["insertadas"] += 1
            cta["formato"] += bool(coincidentes)
            # Las dos versiones de cada condición comparten semilla para el contraste pareado.
            res = composicion(sintetica.valores, bloques_sin, B, (22 + k // 2, j), divisores,
                              CONFIG["razones"], CONFIG["ventana_N3c"], nulos=nulos)
            contar(cta, res, coincidentes)

    resultados = []
    for cond, cta in [(None, base), *conteos.items()]:
        (nu, de), ruido, tipo = cond if cond else ((1, 1), np.nan, "sin inserción")
        for c in perfil or ("—",):
            evaluadas = cta[c, "evaluadas"]
            significativas = cta[c, "significativas"]
            n_muestra = len(muestra)
            resultados.append(dict(escala=(str(nu) if de == 1 else f"{nu}/{de}") if cond else "—",
                                   ruido=ruido, tipo=tipo, combo=c, n_anfitrionas=n_muestra,
                                   n_insertadas=cta["insertadas"], n_formato=cta["formato"],
                                   tasa_formato=cta["formato"] / n_muestra,
                                   n_p_evaluable=evaluadas, n_p_le_005=significativas,
                                   tasa_p_le_005=significativas / n_muestra,
                                   tasa_entre_evaluables=significativas / evaluadas if evaluadas else np.nan,
                                   n_significativas_bloque_solapado=cta[c, "significativas_solapadas"],
                                   B=B))
    return resultados


def perfil_modelo(modelo, bloques, B, divisores, razones, ventana,
                  nulos=NULOS_ORIGINALES, guardar_nulos=False):
    res = composicion(modelo.valores, bloques, B, (2, 0), divisores, razones, ventana,
                      nulos=nulos, guardar_nulos=guardar_nulos, grupos=modelo.limites_grupos_conocidos())
    perfil = tuple(c for c in COMBOS_ORIGINALES if res.p[c] <= CONFIG["alpha"])
    return res, perfil


def sensibilidad(fichas, modelo, bloques_modelo, geometria, B, divisores, perfil, top, duplicados):
    razones, ventana = CONFIG["razones"], CONFIG["ventana_N3c"]
    max_grupos = CONFIG["max_grupos_color"]
    tope = CONFIG["max_cuerdas_sensibilidad"]
    variantes = [("razones 1, 2, 5, 10", CONFIG["razones_sensibilidad"], ventana, max_grupos, None),
                 *((f"N3c ±{a} %", razones, a, max_grupos, None) for a in CONFIG["ventanas_sensibilidad"]),
                 ("F-COL en 1 grupo", razones, ventana, 1, None),
                 (f"solo bloques ≤ {tope} cuerdas", razones, ventana, max_grupos, tope)]
    resultado = []
    top_claves = ubicar(top)
    for nombre, r, v, g, max_cuerdas in variantes:
        bm = bloques_modelo if g == CONFIG["max_grupos_color"] else buscar_bloques(modelo, g)[0]
        nulos = NULOS_ORIGINALES
        if max_cuerdas is not None:
            bm = [b for b in bm if b.fin - b.inicio <= max_cuerdas]
            nulos = NULOS
        res, nuevo_perfil = perfil_modelo(modelo, bm, B, divisores, r, v, nulos=nulos)
        filas = []
        for i, ficha in enumerate(fichas):
            bloques, ventanas, espacio = (geometria[i] if g == CONFIG["max_grupos_color"]
                                          else buscar_bloques(ficha, g))
            numeros = None
            if max_cuerdas is not None:
                numeros = [i + 1 for i, b in enumerate(bloques) if b.fin - b.inicio <= max_cuerdas]
                bloques = [bloques[n - 1] for n in numeros]
            comp = composicion(ficha.valores, bloques, B, (3, i), divisores, r, v, nulos=nulos,
                               grupos=ficha.limites_grupos_conocidos())
            filas.append(fila_perfil(ficha, bloques, comp, perfil, ventanas, espacio, numeros))
        rank = ranking(filas, perfil, duplicados)
        rankeadas = rank[rank["score"].notna()]
        top_alterno = rankeadas.head(CONFIG["top"])
        claves = [(r.quipu_id, r.record_index) for r in top_alterno.itertuples()]
        fuertes = rank[rank["candidato_fuerte"]]
        if max_cuerdas is not None:
            rank_corto = rankeadas
        resultado.append(dict(variante=nombre, n_top_original=len(top_claves), n_top_alterno=len(claves),
                              n_se_mantienen=len(set(claves) & top_claves),
                              se_mantienen=" · ".join(etiqueta(k) for k in claves if k in top_claves),
                              top_alterno=" · ".join(map(etiqueta, claves)),
                              n_rankeadas=len(rankeadas), n_fuertes=len(fuertes),
                              fuertes=" · ".join(etiqueta((f.quipu_id, f.record_index)) for f in fuertes.itertuples()),
                              combos_modelo=" · ".join(nuevo_perfil),
                              **{f"p_QU1001_{c}": res.p[c] for c in COMBOS}, B=B))
    return resultado, rank_corto


def controles(fichas, bloques_modelo, detalle_modelo, res, perfil, perfiles, detalles_corpus):
    a, e = CONFIG["local_modelo"]
    encontrado = next((d for d in detalle_modelo if d["tipo"] == "F-COL" and
                       d["cuerda_inicio"] == a and d["cuerda_fin"] == e), None)
    columnas = "–".join(map(str, CONFIG["tamanos_control"]))
    filas = []
    for uid in (*CONFIG["controles"], *CONFIG["controles_santa"]):
        fichas_control = [f for f in fichas if f.quipu_id == uid]
        for f in fichas_control:
            detalles = detalles_corpus[f.clave]
            cols = [d for d in detalles if d["tipo"] == "F-ESP"]
            esperado = "Contraste Santa" if uid in CONFIG["controles_santa"] else "Contexto"
            resultado = "—"
            if uid in (CONFIG["control_columnas"], CONFIG["control_roto"]):
                hay_columnas = any(d["tamaños"] == columnas and d["umbral_cm"] == CONFIG["t_control"]
                                   for d in cols)
                if uid == CONFIG["control_columnas"]:
                    esperado = "6 columnas publicadas a t = 1 cm"
                    resultado = "Recuperadas" if hay_columnas else "Fallo del control"
                else:
                    esperado = "UR073 roto; ausencia de las 6 columnas"
                    resultado = "Sin F-ESP" if not cols else "F-ESP presente; revisar segmentación"
            p = perfiles[f.clave]
            dist = " · ".join(d["tamaños"] for d in cols) or "—"
            filas.append((etiqueta(f.clave), f.alias, len(f.valores), p["n_F_COL"], p["n_F_ESP"],
                          dist, esperado, resultado))
        if not fichas_control:
            filas.append((uid, "—", "—", "—", "—", "—", "Ficha de control", "Ausente del corpus"))
    cantidad = len(bloques_modelo)
    lineas = ["# Controles del módulo A", "",
              f"**QU1001 F-COL en 7–21**. {'Recuperado.' if encontrado else 'Fallo del control A1.'} "
              f"Bloques detectados en G1–G4: {cantidad}.", ""]
    if encontrado:
        lineas += [f"Tamaños **{encontrado['tamaños']}**. S_ADJ = {fmt(encontrado['S_ADJ'])} "
                   f"de {encontrado['n_pares_evaluables']} pares elegibles. "
                   f"S_UNI = {fmt(encontrado['S_UNI'])}, u = {fmt(encontrado['u'])}. "
                   f"Valores {encontrado['valores']}.", ""]
    lineas += tabla(["Combinación", "p max-T", "En el perfil"],
                    [(c, res.p[c], "Sí" if c in perfil else "—") for c in COMBOS])
    lineas += ["", "## Controles y contrastes en Medium", ""]
    lineas += tabla(["Ficha", "Alias", "Cuerdas", "F-COL", "F-ESP", "Tamaños F-ESP", "Referencia",
                    "Resultado"], filas)
    lineas += ["", "Las columnas de Puruchuco validan la segmentación de UR063. La jerarquía "
               "aritmética publicada se comprueba entre fichas en try-9. Las seis fichas de Santa "
               "sirven de contraste descriptivo de censo y tributo. La identificación individual "
               "con Medrano y Urton sigue pendiente de cotejo documental."]
    return lineas, encontrado, filas


def tabla_ranking(top):
    return tabla(["Puesto", "Ficha", "Región", "Score", "Combos", "p menor", "q de ese p", "Fuerte"],
                 [(i, etiqueta((r["quipu_id"], r["record_index"])), r["region"], r["score"], r["n_combos"],
                   r[f"p_{r['combo_mejor_bloque']}"], r[f"q_{r['combo_mejor_bloque']}"],
                   "Sí" if r["candidato_fuerte"] else "—") for i, r in enumerate(top, 1)])


def candidatos_robustos(fuertes):
    tope = CONFIG["max_cuerdas_sensibilidad"]
    lineas = ["## Candidatos robustos", ""]
    filas, robustos = [], []
    for r in fuertes:
        ficha = etiqueta((r["quipu_id"], r["record_index"]))
        corto = r["n_cuerdas_bloque"] <= tope
        if r["robusto_N1g"] and corto:
            robustos.append(ficha)
        marca = ("Sí" if r["robusto_N1g"] else "No") if np.isfinite(r["p_S_ADJ_N1g"]) else "Sin p"
        filas.append((ficha, marca, r["p_S_ADJ_N1g"], "Sí" if corto else "No", int(r["n_cuerdas_bloque"]),
                      r["n_combos"], int(r["faltantes_mejor_bloque"]), r["tipo_mejor_bloque"]))
    lineas += tabla(["Candidato fuerte", "robusto_N1g", "p N1g (pares)", f"Bloque ≤ {tope}",
                     "Cuerdas", "Combos", "Faltantes", "Tipo"], filas)
    lista = ", ".join(robustos) if robustos else "Ninguno."
    lineas += ["", f"Cumplen los tres criterios (fuerte, robusto_N1g y bloque ≤ {tope} cuerdas). {lista}", "",
               "N1g se contrasta por ficha. El tamaño, el tipo y los faltantes corresponden al mejor bloque "
               "del ranking principal. El bloque de máximo z de N1g puede ser otro."]
    return lineas


def top_detalle(top, detalles_corpus, perfil, fuertes):
    lineas = ["# Top 10 de formato y composición", ""]
    if not top:
        return lineas + ["Sin fichas rankeables con el perfil de QU1001.", "", *candidatos_robustos(fuertes)]
    lineas += tabla_ranking(top)
    for fila in top:
        clave = fila["quipu_id"], fila["record_index"]
        d = detalles_corpus[clave][int(fila["mejor_bloque"]) - 1]
        marcas = [m for m in ("tamaños_iguales", "repetido", "es_2mas4", "espacio_mayor_antes",
                              "N3c_poco_informativo") if d[m]]
        lineas += ["", f"## {etiqueta(clave)} · {d['tipo']} · cuerdas {d['cuerda_inicio']}–{d['cuerda_fin']}",
                   "", f"- Tamaños {d['tamaños']}. Grupos {d['grupo_inicio']}–{d['grupo_fin']}. "
                   f"Conocidos {d['n_conocidos']}, faltantes {d['faltantes']}.",
                   f"- Marcas {', '.join(marcas) or 'ninguna positiva'}. "
                   f"Duplicado de {fila['duplicado_de'] or '—'}.",
                   f"- S_ADJ = {fmt(d['S_ADJ'])} de {d['n_pares_evaluables']} pares. "
                   f"S_UNI = {fmt(d['S_UNI'])}, u = {fmt(d['u'])}. "
                   f"Bloque de máximo z para {fila['combo_mejor_bloque']}.",
                   f"- Valores {d['valores']}.", f"- Colores {d['colores']}.",
                   f"- Pares que cuentan {d['pares'] or 'ninguno'}.", ""]
        lineas += tabla(["Combinación del perfil", "p", "q", "Bloque de máximo z"],
                        [(c, fila[f"p_{c}"], fila[f"q_{c}"], fmt(fila[f"bloque_{c}"]))
                         for c in perfil])
    return [*lineas, "", *candidatos_robustos(fuertes)]


def graficas(out, formato, res, bloque_modelo, pot, perfil):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    fig, ejes = plt.subplots(1, 2, figsize=(9, 4), layout="constrained")
    for eje, metric in zip(ejes, ("bloques", "fichas")):
        filas = sorted((r for r in formato if r["region"] == "total" and r["metrica"] == metric),
                       key=lambda r: (r["tipo"], r["nulo"]))
        for i, fila in enumerate(filas):
            eje.vlines(i + 0.12, fila["ic95_inf"], fila["ic95_sup"], color="#526b83", linewidth=2)
            eje.scatter(i + 0.12, fila["media_nula"], color="#526b83", label="Nulo, IC 95 %" if i == 0 else None)
            eje.scatter(i - 0.12, fila["real"], color="#a14427", label="Real" if i == 0 else None)
        eje.set_xticks(range(len(filas)), [f'{r["tipo"]}\n{r["nulo"]}' for r in filas])
        eje.set(xlim=(-0.45, len(filas) - 0.55), ylabel="Número de " + metric, title=metric.capitalize())
        eje.legend(frameon=False)
    fig.savefig(out / "formato_real_nulo.png", dpi=160)
    plt.close(fig)

    if bloque_modelo:
        i = bloque_modelo["bloque"] - 1
        fig, ejes = plt.subplots(1, len(NULOS), figsize=(11, 4), layout="constrained")
        for eje, nulo in zip(ejes, NULOS):
            indices, sim = res.nulos_adj.get(nulo, ([], None))
            if i in indices:
                valores = sim[:, list(indices).index(i)]
                bins = np.arange(int(valores.min()), int(valores.max()) + 2) - 0.5
                eje.hist(valores, bins=bins, color="#526b83", rwidth=0.86)
            eje.axvline(res.adj[i], color="#a14427", label=f"Real = {fmt(res.adj[i])}")
            eje.set(xlabel="S_ADJ, pares compatibles", ylabel="Réplicas", title=nulo)
            eje.legend(frameon=False)
        fig.savefig(out / "QU1001_S_ADJ.png", dpi=160)
        plt.close(fig)

    series = perfil or ("—",)
    fig, ejes = plt.subplots(len(series), 2, figsize=(9, 2.7 * len(series)), squeeze=False,
                             layout="constrained")
    for c, paneles in zip(series, ejes):
        sin = next(r for r in pot if r["tipo"] == "sin inserción" and r["combo"] == c)
        for ruido, eje in zip(CONFIG["ruidos"], paneles):
            for tipo, estilo in (("real", "-o"), ("señuelo", "--s")):
                filas = [r for r in pot if (r["combo"], r["ruido"], r["tipo"]) == (c, ruido, tipo)]
                filas.sort(key=lambda r: float(r["escala"].split("/")[0]) /
                           float(r["escala"].split("/")[-1]) if "/" in r["escala"] else float(r["escala"]))
                eje.plot([r["escala"] for r in filas], [r["tasa_p_le_005"] if perfil else r["tasa_formato"]
                         for r in filas], estilo, label=tipo)
            if perfil:
                eje.axhline(sin["tasa_p_le_005"], color="#526b83", linestyle=":", label="Sin inserción")
            eje.set(ylim=(-0.03, 1.03), xlabel="Escala", ylabel="Fracción de anfitrionas",
                    title=f"{c if perfil else 'F-COL'} · ruido {ruido:.0%}")
    handles, labels = ejes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside upper center", ncols=len(labels), frameon=False)
    fig.savefig(out / "potencia.png", dpi=160)
    plt.close(fig)


def informe(modo, out, Bf, Bc, tiempos, fichas, perfil, df, top, control_md,
            encontrado, formato, glob, calib, pot, sens, fuentes):
    fuertes = df[df["candidato_fuerte"]].to_dict("records")
    top_claves, fuerte_claves = ubicar(top), ubicar(fuertes)
    fuertes_completas = [etiqueta((r["quipu_id"], r["record_index"])) for r in fuertes
                         if r["n_combos"] == len(perfil)]
    ruta_out = out.relative_to(ROOT)
    ruta_informe = out if modo == "rápida" else OUT.parent.parent
    ruta_salidas = os.path.relpath(out, ruta_informe)
    docs = os.path.relpath(ROOT / "docs", ruta_informe)
    spec = os.path.relpath(ROOT / "try-10/SPEC.md", ruta_informe)
    mapa_desconocido = sorted({f.provenance for f in fichas if f.provenance not in REGION_POR_PROCEDENCIA})
    n_bloques = df["n_F_COL"] + df["n_F_ESP"]
    pares = df[["p_S_ADJ_N1v", "p_S_ADJ_N1g"]].dropna()
    bajo_umbral = (pares <= CONFIG["alpha"]).sum()
    corto = sens[-1]
    color_grupos = next(r for r in formato if r["region"] == "total"
                        and r["nulo"] == "N-tramo-g" and r["metrica"] == "bloques")
    exceso_color = ("El exceso global de bloques F-COL se mantiene con N-tramo-g."
                    if color_grupos["p_superior"] <= CONFIG["alpha"] else
                    "La cola superior de bloques F-COL queda por encima de 0,05 con N-tramo-g.")
    inmoviles_extremos = ""
    lineas = [
        "# Try-10 · Formato y composición", "",
        f"Corrida **{modo}** sobre Open Quipu Medium. Salidas en `{ruta_out}/`. "
        "La unidad es la ficha (QU + record_index) de cuerdas de nivel 1.", "",
        "## Reproducción", "", "```bash", ".venv/bin/python try-10/formato.py --quick",
        ".venv/bin/python try-10/formato.py", "```", "",
        f"Semilla {CONFIG['semilla']}. {Bf} réplicas de formato y {Bc} de composición por ficha. "
        f"Calibración y potencia con {CONFIG['B_calibracion']} y {CONFIG['B_potencia']} réplicas, respectivamente. "
        f"Esta corrida tomó {tiempos['total']:.1f} s hasta generar las figuras "
        f"({tiempos['corpus']:.1f} s hasta terminar los nulos de corpus, "
        f"{tiempos['potencia'] - tiempos['corpus']:.1f} s de calibración y potencia, "
        f"{tiempos['sensibilidad'] - tiempos['potencia']:.1f} s de sensibilidad). "
        f"Pico RSS del proceso {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.0f} MiB.", "",
        "## Método", "",
        "- F-COL enumera ventanas de uno o dos grupos completos con seis rachas alternas de dos códigos Ascher.",
        "- F-ESP corta en huecos medidos ≥ t y busca seis unidades con límites externos estrictamente mayores que "
        "sus separaciones internas. Deduplica por partición, con t igual al menor separador interno.",
        "- Los extremos de la ficha son límites abiertos. Los huecos internos desconocidos impiden usar "
        "ese límite o atravesarlo. N-hueco baraja los huecos medidos, incluido el terminal cuando está registrado.",
        "- N-tramo baraja rachas por segmentos separados por color faltante. N-tramo-g limita cada permutación "
        "a un grupo conocido. Ambos conservan las longitudes de las rachas y vuelven a fusionar los vecinos "
        "del mismo color al reconstruir la ficha. Las fronteras de grupo permanecen fijas.",
        "- S_ADJ cuenta pares positivos vecinos 1:1, 2:1 y 10:1, incluso entre unidades. "
        "S_UNI busca el máximo porcentaje de múltiplos entre unidades 3–100, excluyendo 5, 10, 50 y 100. "
        "Exige cuatro múltiplos y elige la unidad mayor si hay empate.",
        "- N1v baraja valores conocidos en toda la ficha. N1g los baraja dentro de cada grupo conocido. "
        "N3c muestrea dentro de ±25 % preservando el paso de redondeo original. "
        "Los valores faltantes permanecen en su sitio.",
        "- Max-T estandariza cada bloque con su propia media y desviación nula. Compara los máximos "
        "de cada réplica compartida con el máximo observado. Usa la cola superior y la corrección +1.",
        "- Se mantiene el perfil preregistrado en la primera ronda con QU1001 depurado, G1–G4. "
        "El score promedia −log₁₀ p de las combinaciones disponibles. BH se aplica por combinación "
        "a todas las fichas con p. N1g, N-tramo-g y el tope de cuerdas son sensibilidades.",
        "- Las fichas fuertes tienen q ≤ 0,10 en alguna combinación del perfil y p ≤ 0,05 en todas las "
        "del perfil con p disponible. Las marcas estructurales se reportan por bloque.",
        "- La región se asigna por coincidencia exacta con el mapa de la especificación. "
        "Las procedencias sin asignación quedan en desconocido. Cada nulo permuta dentro de una ficha.", "",
        f"Fuentes del criterio y de los contrastes. [Lecturas]({docs}/lecturas.md) · "
        f"[Charla de Rojas]({docs}/fuentes/yt-vid/README.md) · [Especificación]({spec}).", "",
        "## Controles y perfil de QU1001", "",
    ]
    lineas += control_md[2:control_md.index("## Controles y contrastes en Medium")]
    lineas += [f"[Puruchuco, Santa y los demás controles]({ruta_salidas}/controles.md)."]
    if encontrado:
        vals = [int(v) for v in encontrado["valores"].split(" · ") if v != "?" and int(v) >= 1]
        multiplos = sum(v % 40 == 0 for v in vals)
        if vals:
            extremos = []
            for num, den in (CONFIG["escalas"][2], CONFIG["escalas"][-1]):
                _, bajo, alto = limites_redondeo(np.asarray(vals) * num // den, CONFIG["ventana_N3c"])
                extremos.append(np.count_nonzero(bajo == alto))
            inmoviles_extremos = (f" En el bloque original quedan inmóviles {extremos[0]}/{len(vals)} "
                                   f"a escala 1/20 y {extremos[1]}/{len(vals)} a escala ×5.")
            lineas += ["", f"Con u = 40 hay {multiplos} de {len(vals)} valores divisibles "
                       f"en el bloque local ({fmt(multiplos / len(vals))}). "
                       "S_UNI y S_ADJ se calculan con las mismas reglas que en Medium."]
    lineas += ["", "**Perfil activo** " + (", ".join(perfil) if perfil else "ninguno. No hay ranking del género."),
               "", "## Formato real frente a nulo", ""]
    lineas += tabla(["Tipo", "Nulo", "Métrica", "Disponibles", "Real", "Media nula", "IC 95 %", "p sup.", "p inf."],
                    [(r["tipo"], r["nulo"], r["metrica"], r["n_evaluables"], r["real"], r["media_nula"],
                      f'{fmt(r["ic95_inf"])}–{fmt(r["ic95_sup"])}', r["p_superior"], r["p_inferior"])
                     for r in formato if r["region"] == "total"])
    lineas += ["", "Intervalos de conteos permutados, percentiles 2,5 y 97,5. La cola superior contrasta "
               "enriquecimiento y la inferior describe déficits. N-tramo-g conserva el inventario de colores "
               "y las longitudes de racha de cada grupo antes de la fusión. Así se aísla la contribución de "
               f"la alineación entre colores y grupos. {exceso_color} "
               f"[Resultados por región]({ruta_salidas}/formato_nulo.csv).",
               "", "## Test global de composición y calibración", ""]
    lineas += tabla(["Combinación", "Perfil", "p ≤ 0,05", "Evaluables", "Omitidas por duplicado",
                     "Esperadas", "p binomial"],
                    [(r["combo"], "Sí" if r["perfil"] else "—", r["p_le_005"], r["evaluables"],
                      r["duplicados_omitidos"], r["esperados"], r["p_binomial"])
                     for r in glob if r["region"] == "total"])
    lineas += ["", "El test binomial usa 5 % y cola superior. Los duplicados de try-9 con p_hit ≤ 0,05 se "
               "agrupan por ficha enlazada. Para cada combinación se conserva el menor p y su región. "
               "Esta selección y la discreción de los p hacen que la comparación binomial sea orientativa. "
               f"[Resultados por región]({ruta_salidas}/global.csv).", "",
               "N1v rompe la similitud local de magnitudes al mezclar los valores de toda la ficha. N1g conserva "
               "la escala de cada grupo y su posición respecto a los vecinos. La caída de la señal con N1g "
               "indica que esa organización explica parte del exceso de N1v. "
               f"Entre las {len(pares)} fichas con ambos p de pares, antes de contar los duplicados una vez, "
               f"p ≤ 0,05 en {bajo_umbral['p_S_ADJ_N1v']} con N1v y {bajo_umbral['p_S_ADJ_N1g']} con N1g. "
               "S_UNI es constante bajo N1g porque los bloques abarcan grupos completos y el nulo conserva "
               "sus multiconjuntos de valores. Su p y su q quedan sin evaluar.", ""]
    lineas += tabla(["Calibración", "Pseudofichas", "Con p", "Tasa p ≤ 0,05", "Tasa p ≤ 0,10", "Media p"],
                    [(r["combo"], r["n_muestras"], r["n_evaluables"], r["tasa"],
                      r["tasa_le_010"], r["media_p"]) for r in calib])
    lineas += ["", "La calibración usa pseudofichas del nulo respectivo y réplicas nuevas e independientes. "
               "S_ADJ es un conteo entero. Los empates frecuentes con el observado se incluyen en la cola "
               f"superior, lo que hace conservador el test. [Conteos e intervalos de calibración]({ruta_salidas}/calibracion.csv).",
               "", "## Potencia", "",
               "Las tasas usan como denominador todas las anfitrionas muestreadas. La detección de formato "
               "exige un F-COL que cubra al menos 12 de las 15 cuerdas insertadas. En la fila sin inserción "
               "se cuenta cualquier F-COL. El CSV identifica también los casos cuyo bloque de máximo z "
               f"solapa la inserción. [Todas las escalas y niveles de ruido]({ruta_salidas}/potencia.csv).", ""]
    pot_grupos = defaultdict(list)
    for p in pot:
        if p["escala"] in ("—", "1"):
            pot_grupos[(p["escala"], p["ruido"] if np.isfinite(p["ruido"]) else None, p["tipo"])].append(p)
    lineas += tabla(["Escala", "Ruido", "Caso", "Insertadas", "Formato", *perfil],
                    [(*k, rs[0]["n_insertadas"], f'{rs[0]["n_formato"]}/{rs[0]["n_anfitrionas"]}',
                      *(f'{r["n_p_le_005"]}/{r["n_anfitrionas"]}' for r in rs if r["combo"] in perfil))
                     for k, rs in pot_grupos.items()])
    lineas += ["", "Se sortean 100 anfitrionas de al menos diez cuerdas. Si faltan dos colores, huecos "
               "medidos o una frontera interna entre grupos conocidos, la anfitriona se conserva en el "
               "denominador y no admite la inserción. El caso con ruido requiere además valores conocidos "
               "para los reemplazos. El señuelo baraja los mismos quince valores después "
               "del ruido. Ambos casos comparten anfitriona, frontera y colores. En empates de frecuencia "
               "de color se usa el orden lexicográfico de los códigos. Las anfitrionas sin inserción dan "
               "una tasa base que puede incluir señales del propio corpus.", "",
               "A escala 1/20 abundan valores tan pequeños que solo admiten el original dentro de ±25 %. "
               "A escala ×5, valores como 200, 300 y 2.000 caen en pasos gruesos de 100, 100 y 1.000, "
               "respectivamente, y también quedan inmóviles. Cuando superan la mitad del bloque, N3c "
               f"se vuelve poco informativo.{inmoviles_extremos} S_UNI del bloque depende del multiconjunto "
               "de valores y es igual en la inserción original y en el señuelo barajado. El p de ficha puede "
               "variar cuando el máximo incluye otros bloques.", "", "## Top 10", ""]
    lineas += tabla_ranking(top) if top else ["Sin ranking. El perfil quedó vacío o sin p evaluables."]
    lineas += ["", "Candidatos fuertes. " + (", ".join(etiqueta((r["quipu_id"], r["record_index"]))
                                                    for r in fuertes) or "Ninguno."),
               "Fuertes con todas las combinaciones del perfil evaluadas. "
               + (", ".join(fuertes_completas) or "Ninguna."), "",
               "El mejor bloque maximiza z en la combinación con menor p de la ficha. "
               f"[Detalle por cuerda]({ruta_salidas}/top10.md).",
               "", "## Sensibilidad", ""]
    lineas += tabla(["Variante", "Con ranking", "Fuertes", "Coincidencias top 10", "Perfil alterno de QU1001"],
                    [(r["variante"], r["n_rankeadas"], r["n_fuertes"],
                      f'{r["n_se_mantienen"]}/{r["n_top_original"]}', r["combos_modelo"] or "Vacío") for r in sens])
    lineas += ["", "Los rankings alternos fijan el perfil original para aislar cada cambio. "
               f"[Coincidencias y p de QU1001]({ruta_salidas}/sensibilidad.csv).", "",
               f"Con el tope de {CONFIG['max_cuerdas_sensibilidad']} cuerdas de try-2-m se recalculan max-T "
               f"y BH sobre los bloques admitidos. Fuertes con el tope ({corto['n_fuertes']}). "
               f"{corto['fuertes'] or 'Ninguno.'} [Ranking con el tope]({ruta_salidas}/ranking_hasta_40.csv).", "",
               "## Comparación con otros intentos", ""]
    lineas += tabla(["Salida", "Top 10", "Fuertes"],
                    [(nombre, f"{len(ids & top_claves)} · " +
                      (", ".join(map(etiqueta, sorted(ids & top_claves))) or "—"),
                      f"{len(ids & fuerte_claves)} · " +
                      (", ".join(map(etiqueta, sorted(ids & fuerte_claves))) or "—"))
                     for nombre, ids in fuentes.items()])
    lineas += ["", "Los cruces usan QU y record_index. En los hits de try-9 entran ambos extremos de la relación. "
               "La tabla de try-6 incluye todos sus hallazgos y distingue la selección publicada.", "",
               "## Qué se pudo evaluar y límites", "",
               f"- Se leyeron **{len(df)} fichas** de Medium. "
               f"{int((df['n_ventanas_F_COL_evaluables'] > 0).sum())} tenían alguna ventana F-COL de "
               f"al menos seis cuerdas con color completo y {int(df['F_ESP_evaluable'].sum())} podían probar F-ESP.",
               f"- **{int((n_bloques > 0).sum())} fichas** tuvieron formato y "
               f"**{int((n_bloques == 0).sum())}** quedaron sin bloque. Encontramos "
               f"{n_bloques.sum()} bloques en el corpus, de los cuales {df['n_bloques_evaluables'].sum()} "
               f"superaron los mínimos de cobertura. {int(((n_bloques > 0) & ~df['evaluable']).sum())} fichas "
               f"con formato quedaron sin bloque de composición evaluable.",
               f"- **{int(df['score'].notna().sum())} fichas** tuvieron algún p del perfil. "
               f"Fichas con cobertura de composición y sin p del perfil: "
               f"{int((df['evaluable'] & df['score'].isna()).sum())}. "
               "Fichas sin p por combinación "
               + ", ".join(f"{c} {df[f'p_{c}'].isna().sum()}/{len(df)}" for c in COMBOS) + ".",
               f"- N3c tuvo {df['n_bloques_N3c_poco_informativos'].sum()} bloques con más de la mitad "
               f"de positivos inmóviles entre los evaluables, repartidos en {df['N3c_poco_informativo'].sum()} "
               "fichas. También se omiten bloques con dispersión nula igual a cero.",
               "- Una coincidencia indica estructura compatible. El orden fijo de extractores, tejedores, "
               "pastores, productores, cazadores y artesanos requiere conocer el contenido. Los datos tampoco "
               "permiten comprobar si un número registra cantidad o identidad. Urton (2025, p. 215) "
               "estima que cerca de un décimo podría ser de este último tipo.",
               "- El corpus sobrerrepresenta la costa. La asignación regional es descriptiva y los tests de "
               "procedencias pequeñas tienen poca potencia. El espaciado de QU1001 es ilustrativo.",
               "- La revisión independiente reprodujo los 32 F-COL y S_ADJ bloque a bloque. "
               "Para F-ESP señaló QU0515 como único caso límite por un grupo terminal con id 0. "
               "Se conserva el tratamiento original del grupo desconocido.",
               "- Procedencias con cadena sin mapeo explícito. "
               + (", ".join(f"«{p}»" for p in mapa_desconocido) or "Ninguna.") , "",
               "Open Quipu Medium y Huánuco, commit 00f56d77fd021ead55177dd046c34340638c2609. "
               f"[Esquema y referencia del corpus]({docs}/datos.md).", ""]
    return [*lineas, *candidatos_robustos(fuertes)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="19 nulos de formato y 99 de composición")
    args = parser.parse_args()
    t0 = perf_counter()
    tiempos = {}
    modo = "rápida" if args.quick else "completa"
    out = OUT / "quick" if args.quick else OUT
    Bf = CONFIG["B_formato_quick" if args.quick else "B_formato"]
    Bc = CONFIG["B_composicion_quick" if args.quick else "B_composicion"]
    out.mkdir(parents=True, exist_ok=True)

    fichas = list(leer_fichas("medium"))
    modelo, = leer_fichas("huanuco")
    sin_mapeo = sorted({f.provenance for f in fichas if f.provenance not in REGION_POR_PROCEDENCIA})
    print(f"{len(fichas)} fichas. Procedencias sin mapeo explícito: {sin_mapeo}", flush=True)
    max_corpus = max(np.nanmax(f.valores) for f in fichas if np.isfinite(f.valores).any())
    max_sintetica = np.max(modelo.valores) * max(n / d for n, d in CONFIG["escalas"])
    max_sim = int(max(max_corpus, max_sintetica) * (100 + max(CONFIG["ventanas_sensibilidad"])) / 100)
    divisores = tabla_divisores(max_sim, UNIDADES)

    bloques_modelo = buscar_bloques(modelo, CONFIG["max_grupos_color"])[0]
    a, e = CONFIG["local_modelo"]
    referencia_ok = any(b.tipo == "F-COL" and modelo.orden[b.inicio] == a and modelo.orden[b.fin - 1] == e
                        for b in bloques_modelo)
    print(f"Control QU1001 F-COL 7–21: {'recuperado' if referencia_ok else 'FALLO A1'}", flush=True)
    res, _ = perfil_modelo(modelo, bloques_modelo, Bc, divisores, CONFIG["razones"],
                           CONFIG["ventana_N3c"], nulos=NULOS, guardar_nulos=True)
    perfil = CONFIG["perfil_preregistrado"] if referencia_ok else ()
    print(f"Perfil QU1001: {perfil or 'vacío'}. p: {res.p}", flush=True)
    detalle_modelo = detalles(modelo, bloques_modelo, res, CONFIG["razones"])
    fuentes, duplicados = cruces_previos()
    geometria, filas, detalles_corpus, conteos_nulo = [], [], {}, []
    for i, ficha in enumerate(fichas):
        hallados = buscar_bloques(ficha, CONFIG["max_grupos_color"])
        bloques, ventanas, espacio = hallados
        geometria.append(hallados)
        comp = composicion(ficha.valores, bloques, Bc, (3, i), divisores, CONFIG["razones"],
                           CONFIG["ventana_N3c"], nulos=NULOS, grupos=ficha.limites_grupos_conocidos())
        filas.append(fila_perfil(ficha, bloques, comp, perfil, ventanas, espacio))
        detalles_corpus[ficha.clave] = detalles(ficha, bloques, comp, CONFIG["razones"])
        conteos_nulo.append(nulo_formato(ficha, Bf, i, ventanas, espacio))
    df = ranking(filas, perfil, duplicados)
    top = df[df["score"].notna()].head(CONFIG["top"]).to_dict("records")
    formato = resumen_formato(fichas, np.array([[f["n_F_COL"], f["n_F_ESP"]] for f in filas]),
                              np.array(conteos_nulo),
                              np.array([[f["n_ventanas_F_COL_evaluables"] > 0, f["F_ESP_evaluable"]]
                                        for f in filas]))
    glob = test_global(df, perfil, duplicados)
    control_md, encontrado, filas_control = controles(
        fichas, bloques_modelo, detalle_modelo, res, perfil,
        {(f["quipu_id"], f["record_index"]): f for f in filas}, detalles_corpus)
    for fila in filas_control:
        if fila[0] in (CONFIG["control_columnas"], CONFIG["control_roto"]):
            print(f"Control {fila[0]}: {fila[-1]}. Tamaños: {fila[5]}", flush=True)
    tiempos["corpus"] = perf_counter() - t0
    print(f"Corpus y nulos listos en {tiempos['corpus']:.1f} s. Rankeadas: {df['score'].notna().sum()}.",
          flush=True)

    calib = calibracion(fichas, geometria, CONFIG["n_calibracion"], CONFIG["B_calibracion"], divisores)
    pot = potencia(fichas, geometria, modelo, perfil, CONFIG["B_potencia"], CONFIG["n_potencia"], divisores)
    tiempos["potencia"] = perf_counter() - t0
    print(f"Calibración y potencia listas en {tiempos['potencia']:.1f} s.", flush=True)
    sens, rank_corto = sensibilidad(fichas, modelo, bloques_modelo, geometria, Bc, divisores, perfil, top, duplicados)
    tiempos["sensibilidad"] = perf_counter() - t0

    bloques_exportados = [*detalle_modelo, *(b for ds in detalles_corpus.values() for b in ds)]
    pd.DataFrame(bloques_exportados).drop(columns=["valores", "colores", "pares"], errors="ignore").to_csv(
        out / "bloques_formato.csv", index=False)
    df.to_csv(out / "perfiles.csv", index=False)
    rank_corto.to_csv(out / "ranking_hasta_40.csv", index=False)
    for nombre, datos in (("formato_nulo", formato), ("global", glob), ("calibracion", calib),
                          ("potencia", pot), ("sensibilidad", sens)):
        csv_salida(out, nombre, datos)
    md_salida(out / "controles.md", control_md)
    fuertes = df[df["candidato_fuerte"]].to_dict("records")
    md_salida(out / "top10.md", top_detalle(top, detalles_corpus, perfil, fuertes))
    gc.collect()
    with TemporaryDirectory(dir=out) as cache_matplotlib:
        os.environ["MPLCONFIGDIR"] = cache_matplotlib
        graficas(out, formato, res, encontrado, pot, perfil)
    tiempos["total"] = perf_counter() - t0
    ruta_informe = out / "FORMATO.md" if args.quick else OUT.parent.parent / "FORMATO.md"
    md_salida(ruta_informe, informe(modo, out, Bf, Bc, tiempos, fichas, perfil, df, top, control_md,
                                  encontrado, formato, glob, calib, pot, sens, fuentes))
    print(f"Corrida {modo} terminada en {perf_counter() - t0:.1f} s. "
          f"Pico RSS: {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.0f} MiB. "
          f"Salidas: {out.relative_to(ROOT)}", flush=True)


if __name__ == "__main__":
    main()
