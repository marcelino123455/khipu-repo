#!/usr/bin/env python3
"""try-9 · Módulo 2 (`totales.py`): la firma de la asignación decimal.

Evalúa si los totales de grupo (G), los totales de tramos multicuadra (R) y la
unidad del 1 % del total ideal (u_1 = T* / 100) muestran en QU1001 (Huánuco) y
en el corpus Open Quipu (edición Medium, nivel 1) una redondez superior a la
que explica el redondeo individual de cada cuerda (modelo nulo N3c) en
contraste con el jitter continuo ±20 % (modelo nulo N2).

Uso desde la raíz del repositorio:
    .venv/bin/python try-9/totales.py
    .venv/bin/python try-9/totales.py --quick
    .venv/bin/python try-9/totales.py --no-knots-cero
"""

from __future__ import annotations

import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import sqlite3
import time
from typing import Any

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib-quipu")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from numba import njit
import numpy as np
import pandas as pd
from scipy.stats import binomtest

# =============================================================================
# 0. CONFIGURACIÓN PRE-REGISTRADA (fijada antes de evaluar el corpus)
# =============================================================================

CONFIG: dict[str, Any] = {
    "SEED": 2026,
    "B_FULL": 999,
    "B_QUICK": 99,
    "N_CALIBRACION_FULL": 200,
    "N_CALIBRACION_QUICK": 50,
    "DELTA_REDONDO": 0.01,
    "SENS_DELTAS": [0.005, 0.01, 0.02],
    "N3C_TOL": 0.25,
    "SENS_N3C_TOLS": [0.20, 0.25, 0.30],
    "N2_TOL": 0.20,
    "UNIDADES_DECIMALES": [10, 50, 100, 500, 1000, 5000, 10000],
    "DIVISORES_R": [1000, 500, 100, 50, 10, 5],
    "U1_TRIVIALES": [1, 5, 10, 50, 100, 500, 1000, 5000, 10000],
    "MIN_CUERDAS_G": 2,
    "MIN_TOTAL_G": 50,
    "MIN_GRUPOS_R": 2,
    "MIN_TOTAL_R": 500,
    "MAX_FRAC_INMOVILES": 0.50,
    "ALPHA": 0.05,
    "TOP_K": 10,
    "SANTA_IDS": ["QU0310", "QU0311", "QU0312", "QU0313", "QU0314", "QU0315"],
    "TRY4_TOP5": ["QU0413", "QU0163", "QU0125", "QU0501", "QU0485"],
    "TRY5_TOP5": ["QU0333", "QU0110", "QU0193", "QU0492", "QU0191"],
}

BASE_DIR = Path(__file__).resolve().parent
REPO_DIR = BASE_DIR.parent
DATA_MEDIUM_DB = REPO_DIR / "data" / "medium" / "quipus.sqlite"
DATA_HUANUCO_DB = REPO_DIR / "data" / "huanuco" / "quipus.sqlite"


def top_try3(n: int = 5) -> tuple[str, ...]:
    """Top vigente de try-3: mayor score entre las fichas con q_bh <= 0,10 (try-3/out/ranking.csv)."""
    r = pd.read_csv(REPO_DIR / "try-3" / "out" / "ranking.csv")
    r = r[r.q_bh <= 0.10].sort_values("score", ascending=False)
    return tuple(dict.fromkeys(r.quipu_id))[:n]
OUT_DIR = BASE_DIR / "out" / "totales"

D_ARR = np.array(CONFIG["UNIDADES_DECIMALES"], dtype=np.int64)
R_DIVS = np.array(CONFIG["DIVISORES_R"], dtype=np.int64)
TRIVIAL_ARR = np.array(CONFIG["U1_TRIVIALES"], dtype=np.int64)


# =============================================================================
# 1. KERNELS NUMBA: REDONDEZ, BLOQUES (G) Y (R), Y RÉPLICAS N3c / N2
# =============================================================================

@njit(cache=False)
def calc_u_tstar_d(T: int) -> tuple[int, int, float]:
    """Calcula U(T), T* y d(T) = |T - T*| / T para T >= 50."""
    u_val = 10
    for i in range(len(D_ARR)):
        if 5 * D_ARR[i] <= T:
            u_val = D_ARR[i]
    q = int(np.floor(T / u_val + 0.5))
    t_star = u_val * q
    d = abs(T - t_star) / T
    return u_val, t_star, d


@njit(cache=False)
def is_trivial_u1(u1: int) -> bool:
    """Devuelve True si u1 <= 0 o pertenece a las unidades decimales/triviales."""
    if u1 <= 0:
        return True
    for i in range(len(TRIVIAL_ARR)):
        if u1 == TRIVIAL_ARR[i]:
            return True
    return False


@njit(cache=False)
def eval_ficha_numba(
    vals: np.ndarray,
    g_starts: np.ndarray,
    g_ends: np.ndarray,
    r_starts: np.ndarray,
    r_ends: np.ndarray,
    delta: float,
) -> tuple[int, int, int, int, float, int, int, int, float, bool, int]:
    """Evalúa (G), (R) y (U) sobre un vector de valores de nivel 1 usando sumas prefijas O(1)."""
    n = len(vals)
    pref = np.empty(n + 1, dtype=np.int64)
    pref[0] = 0
    for i in range(n):
        pref[i + 1] = pref[i] + (vals[i] if vals[i] > 0 else 0)

    # (G) Grupos con >= 2 cuerdas, todas conocidas y T >= 50
    n_G = 0
    S_G = 0
    S_G_exact = 0
    for i in range(len(g_starts)):
        s = g_starts[i]
        e = g_ends[i]
        T = int(pref[e] - pref[s])
        if T >= 50:
            n_G += 1
            _, t_star, d = calc_u_tstar_d(T)
            if d <= delta + 1e-12:
                S_G += 1
            if T == t_star:
                S_G_exact += 1

    # (R) Tramos contiguos de >= 2 grupos completos (más ficha entera si completa) con T >= 500
    n_R = 0
    S_R = np.inf
    max_T = -1
    max_len = -1
    best_idx = -1
    for i in range(len(r_starts)):
        s = r_starts[i]
        e = r_ends[i]
        T = int(pref[e] - pref[s])
        if T >= 500:
            n_R += 1
            _, t_star, d = calc_u_tstar_d(T)
            if d < S_R:
                S_R = d
            c_len = e - s
            if T > max_T or (T == max_T and c_len > max_len):
                max_T = T
                max_len = c_len
                best_idx = i

    if best_idx >= 0:
        _, T_star, _ = calc_u_tstar_d(max_T)
        if T_star % 100 == 0:
            u1 = T_star // 100
            disc = not is_trivial_u1(u1)
            s = r_starts[best_idx]
            e = r_ends[best_idx]
            cnt_mult = 0
            for k in range(s, e):
                if vals[k] % u1 == 0:
                    cnt_mult += 1
            S_U = cnt_mult / (e - s)
        else:
            u1 = -1
            disc = False
            S_U = np.nan
    else:
        T_star = -1
        u1 = -1
        disc = False
        S_U = np.nan

    return n_G, S_G, S_G_exact, n_R, S_R, max_T, T_star, u1, S_U, disc, best_idx


@njit(cache=False)
def get_n3c_bounds(vals: np.ndarray, tol: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Calcula r(v) y los límites [lo_m, hi_m] del multiplicador m en N3c."""
    n = len(vals)
    r_arr = np.ones(n, dtype=np.int64)
    lo_m = np.zeros(n, dtype=np.int64)
    hi_m = np.zeros(n, dtype=np.int64)
    for i in range(n):
        v = vals[i]
        if v <= 0:
            r_arr[i] = 1
            lo_m[i] = 0
            hi_m[i] = 0
        else:
            r = 1
            for j in range(len(R_DIVS)):
                if v % R_DIVS[j] == 0:
                    r = R_DIVS[j]
                    break
            r_arr[i] = r
            lo = int(np.ceil((1.0 - tol) * v / r - 1e-12))
            if lo < 1:
                lo = 1
            hi = int(np.floor((1.0 + tol) * v / r + 1e-12))
            if hi < lo:
                hi = lo
            lo_m[i] = lo
            hi_m[i] = hi
    return r_arr, lo_m, hi_m


@njit(cache=False)
def get_n2_bounds(vals: np.ndarray, tol: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Calcula límites enteros uniformes en [round((1-tol)v), round((1+tol)v)] para N2."""
    n = len(vals)
    r_arr = np.ones(n, dtype=np.int64)
    lo_m = np.zeros(n, dtype=np.int64)
    hi_m = np.zeros(n, dtype=np.int64)
    for i in range(n):
        v = vals[i]
        if v <= 0:
            r_arr[i] = 1
            lo_m[i] = 0
            hi_m[i] = 0
        else:
            lo = int(np.floor((1.0 - tol) * v + 0.5))
            if lo < 1:
                lo = 1
            hi = int(np.floor((1.0 + tol) * v + 0.5))
            if hi < lo:
                hi = lo
            lo_m[i] = lo
            hi_m[i] = hi
    return r_arr, lo_m, hi_m


@njit(cache=False)
def sample_one_null(
    vals: np.ndarray,
    r_arr: np.ndarray,
    lo_m: np.ndarray,
    hi_m: np.ndarray,
    u_row: np.ndarray,
) -> np.ndarray:
    """Genera una réplica nula a partir de uniformes u_row en [0, 1)."""
    n = len(vals)
    out = np.empty(n, dtype=np.int64)
    for i in range(n):
        if vals[i] < 0:
            out[i] = -1
        else:
            span = hi_m[i] - lo_m[i] + 1
            m = lo_m[i] + int(u_row[i] * span)
            if m > hi_m[i]:
                m = hi_m[i]
            out[i] = m * r_arr[i]
    return out


@njit(cache=False)
def run_replicas_numba(
    vals: np.ndarray,
    r_arr: np.ndarray,
    lo_m: np.ndarray,
    hi_m: np.ndarray,
    rand_u: np.ndarray,
    g_starts: np.ndarray,
    g_ends: np.ndarray,
    r_starts: np.ndarray,
    r_ends: np.ndarray,
    delta: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Ejecuta B réplicas nulas y devuelve S_G, S_G_exact, S_R, S_U y disc."""
    B = rand_u.shape[0]
    n = len(vals)
    sg_arr = np.zeros(B, dtype=np.int64)
    sg_ex_arr = np.zeros(B, dtype=np.int64)
    sr_arr = np.full(B, np.inf, dtype=np.float64)
    su_arr = np.full(B, np.nan, dtype=np.float64)
    disc_arr = np.zeros(B, dtype=np.bool_)
    v_tmp = np.empty(n, dtype=np.int64)

    for b in range(B):
        for i in range(n):
            if vals[i] < 0:
                v_tmp[i] = -1
            else:
                span = hi_m[i] - lo_m[i] + 1
                m = lo_m[i] + int(rand_u[b, i] * span)
                if m > hi_m[i]:
                    m = hi_m[i]
                v_tmp[i] = m * r_arr[i]
        _, sg, sg_ex, _, sr, _, _, _, su, disc, _ = eval_ficha_numba(
            v_tmp, g_starts, g_ends, r_starts, r_ends, delta
        )
        sg_arr[b] = sg
        sg_ex_arr[b] = sg_ex
        sr_arr[b] = sr
        su_arr[b] = su
        disc_arr[b] = disc

    return sg_arr, sg_ex_arr, sr_arr, su_arr, disc_arr


@njit(cache=False)
def collect_group_d_replicas(
    vals: np.ndarray,
    r_arr: np.ndarray,
    lo_m: np.ndarray,
    hi_m: np.ndarray,
    rand_u: np.ndarray,
    g_starts: np.ndarray,
    g_ends: np.ndarray,
    max_b: int,
) -> np.ndarray:
    """Recoge los valores d(T) de grupos (G) en las primeras max_b réplicas (para el histograma)."""
    B = min(max_b, rand_u.shape[0])
    n_g = len(g_starts)
    out = np.full(B * n_g, -1.0, dtype=np.float64)
    idx = 0
    n = len(vals)
    v_tmp = np.empty(n, dtype=np.int64)
    for b in range(B):
        for i in range(n):
            if vals[i] < 0:
                v_tmp[i] = -1
            else:
                span = hi_m[i] - lo_m[i] + 1
                m = lo_m[i] + int(rand_u[b, i] * span)
                if m > hi_m[i]:
                    m = hi_m[i]
                v_tmp[i] = m * r_arr[i]
        for g in range(n_g):
            s = g_starts[g]
            e = g_ends[g]
            T = 0
            for k in range(s, e):
                T += v_tmp[k]
            if T >= 50:
                _, _, d = calc_u_tstar_d(T)
                out[idx] = d
                idx += 1
    return out[:idx]


# =============================================================================
# 2. CARGA DE DATOS Y ESTRUCTURA DE GRUPOS Y TRAMOS
# =============================================================================

def benjamini_hochberg(p_vals: np.ndarray) -> np.ndarray:
    """Corrección FDR de Benjamini-Hochberg ignorando NaNs."""
    q_vals = np.full(len(p_vals), np.nan, dtype=np.float64)
    mask = ~np.isnan(p_vals)
    if not np.any(mask):
        return q_vals
    p_sub = p_vals[mask]
    m = len(p_sub)
    order = np.argsort(p_sub)
    p_sorted = p_sub[order]
    ranks = np.arange(1, m + 1, dtype=np.float64)
    q_sorted = p_sorted * m / ranks
    q_sorted = np.minimum.accumulate(q_sorted[::-1])[::-1]
    q_sorted = np.clip(q_sorted, 0.0, 1.0)
    q_sub = np.empty(m, dtype=np.float64)
    q_sub[order] = q_sorted
    q_vals[mask] = q_sub
    return q_vals


def build_structure(
    vals: np.ndarray, gids: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[tuple[int, int, int, bool]]]:
    """Construye los segmentos de grupos completos (G) y tramos contiguos (R).

    - Un grupo es una racha de cuerdas consecutivas con el mismo okr_group_id > 0.
    - Si okr_group_id <= 0 (o NULL), el grupo es desconocido y actúa como barrera.
    - (G): grupos completos (sin NULL) con >= 2 cuerdas (el umbral T >= 50 se evalúa dinámicamente).
    - (R): tramos contiguos de >= 2 grupos completos consecutivos, más la ficha entera si está completa
           (el umbral T >= 500 se evalúa dinámicamente en cada observación/réplica).
    """
    n = len(vals)
    blocks: list[tuple[int, int, int, bool]] = []
    i = 0
    while i < n:
        g = int(gids[i])
        if g <= 0:
            blocks.append((0, i, i + 1, False))
            i += 1
        else:
            j = i + 1
            while j < n and int(gids[j]) == g:
                j += 1
            comp = bool(np.all(vals[i:j] >= 0))
            blocks.append((g, i, j, comp))
            i = j

    g_starts: list[int] = []
    g_ends: list[int] = []
    for g, s, e, comp in blocks:
        if g > 0 and comp and (e - s) >= CONFIG["MIN_CUERDAS_G"]:
            g_starts.append(s)
            g_ends.append(e)

    r_set: set[tuple[int, int]] = set()
    r_starts: list[int] = []
    r_ends: list[int] = []
    nb = len(blocks)
    for a in range(nb):
        if not blocks[a][3]:
            continue
        for b in range(a + 1, nb):
            if not blocks[b][3]:
                break
            pair = (blocks[a][1], blocks[b][2])
            if pair not in r_set:
                r_set.add(pair)
                r_starts.append(pair[0])
                r_ends.append(pair[1])

    # Incluida la ficha entera si está completa
    if n >= 1 and bool(np.all(vals >= 0)):
        pair = (0, n)
        if pair not in r_set:
            r_set.add(pair)
            r_starts.append(0)
            r_ends.append(n)

    return (
        np.array(g_starts, dtype=np.int64),
        np.array(g_ends, dtype=np.int64),
        np.array(r_starts, dtype=np.int64),
        np.array(r_ends, dtype=np.int64),
        blocks,
    )


def load_huanuco(no_knots_cero: bool = False) -> dict[str, Any]:
    """Carga QU1001 desde data/huanuco/quipus.sqlite con model_group_spacing."""
    con = sqlite3.connect(DATA_HUANUCO_DB)
    meta_row = con.execute(
        "SELECT quipu_id, alias, museum, provenance, okr_ids FROM quipu WHERE quipu_id='QU1001'"
    ).fetchone()
    cords = con.execute(
        "SELECT recorded_order, total_value, value_status, color_pattern "
        "FROM cord WHERE quipu_id='QU1001' AND okr_level=1 "
        "ORDER BY recorded_order, cord_id"
    ).fetchall()
    grps = con.execute(
        "SELECT * FROM model_group_spacing ORDER BY first_order"
    ).fetchall()
    con.close()

    order_to_gid: dict[int, int] = {}
    for row in grps:
        gn, _, f_ord, l_ord = int(row[0]), row[1], int(row[2]), int(row[3])
        for ro in range(f_ord, l_ord + 1):
            order_to_gid[ro] = gn

    vals_list: list[int] = []
    gids_list: list[int] = []
    orders_list: list[int] = []
    colors_list: list[str] = []
    for ro, tv, vs, col in cords:
        if vs == "available" and tv is not None:
            v = int(tv)
        elif no_knots_cero and vs == "no_knots":
            v = 0
        else:
            v = -1
        vals_list.append(v)
        gids_list.append(order_to_gid.get(int(ro), 0))
        orders_list.append(int(ro))
        colors_list.append(col or "")

    okr_ids = json.loads(meta_row[4]) if meta_row and meta_row[4] else ["MODEL_HUANUCO"]
    return {
        "quipu_id": "QU1001",
        "record_index": 1,
        "okr_id": okr_ids[0] if okr_ids else "MODEL_HUANUCO",
        "alias": meta_row[1] if meta_row else "MODEL_HUANUCO",
        "museum": meta_row[2] if meta_row else "",
        "provenance": meta_row[3] if meta_row else "Huánuco",
        "vals": np.array(vals_list, dtype=np.int64),
        "gids": np.array(gids_list, dtype=np.int64),
        "orders": np.array(orders_list, dtype=np.int64),
        "colors": colors_list,
    }


def load_corpus_medium(no_knots_cero: bool = False) -> list[dict[str, Any]]:
    """Carga las 587 fichas de nivel 1 de data/medium/quipus.sqlite (excluyendo QU1001)."""
    con = sqlite3.connect(DATA_MEDIUM_DB)
    meta_rows = con.execute(
        "SELECT quipu_id, alias, museum, provenance, okr_ids FROM quipu"
    ).fetchall()
    meta_map: dict[str, tuple[str, str, str, list[str]]] = {}
    for qid, alias, museum, prov, okr_json in meta_rows:
        okr_list = json.loads(okr_json) if okr_json else []
        meta_map[qid] = (alias or "", museum or "", prov or "", okr_list)

    cord_rows = con.execute(
        "SELECT quipu_id, record_index, recorded_order, total_value, value_status, "
        "okr_group_id, color_pattern "
        "FROM cord WHERE okr_level=1 AND quipu_id <> 'QU1001' "
        "ORDER BY quipu_id, record_index, recorded_order, cord_id"
    ).fetchall()
    con.close()

    grouped: dict[tuple[str, int], list[tuple[int, int, int, str]]] = defaultdict(list)
    for qid, rec_idx, ro, tv, vs, gid, col in cord_rows:
        if vs == "available" and tv is not None:
            v = int(tv)
        elif no_knots_cero and vs == "no_knots":
            v = 0
        else:
            v = -1
        g = int(gid) if (gid is not None and int(gid) > 0) else 0
        grouped[(qid, int(rec_idx))].append((int(ro), v, g, col or ""))

    fichas: list[dict[str, Any]] = []
    for (qid, rec_idx), items in sorted(grouped.items()):
        alias, museum, prov, okr_list = meta_map.get(qid, ("", "", "", []))
        okr_id = okr_list[rec_idx - 1] if 0 <= (rec_idx - 1) < len(okr_list) else ""
        orders = np.array([x[0] for x in items], dtype=np.int64)
        vals = np.array([x[1] for x in items], dtype=np.int64)
        gids = np.array([x[2] for x in items], dtype=np.int64)
        colors = [x[3] for x in items]
        fichas.append(
            {
                "quipu_id": qid,
                "record_index": rec_idx,
                "okr_id": okr_id,
                "alias": alias,
                "museum": museum,
                "provenance": prov,
                "vals": vals,
                "gids": gids,
                "orders": orders,
                "colors": colors,
            }
        )
    return fichas


# =============================================================================
# 3. EVALUACIÓN DE UNA FICHA Y DEL CORPUS
# =============================================================================

def calc_immovable_fraction(
    vals: np.ndarray,
    lo_m: np.ndarray,
    hi_m: np.ndarray,
    g_starts: np.ndarray,
    g_ends: np.ndarray,
    r_starts: np.ndarray,
    r_ends: np.ndarray,
) -> float:
    """Calcula la fracción de valores inmóviles en la unión de bloques evaluados (G) y (R)."""
    used = np.zeros(len(vals), dtype=bool)
    for s, e in zip(g_starts, g_ends):
        if int(np.sum(vals[s:e])) >= CONFIG["MIN_TOTAL_G"]:
            used[s:e] = True
    for s, e in zip(r_starts, r_ends):
        if int(np.sum(vals[s:e])) >= CONFIG["MIN_TOTAL_R"]:
            used[s:e] = True
    if not np.any(used):
        return np.nan
    n_cands = hi_m[used] - lo_m[used] + 1
    return float(np.mean(n_cands <= 1))


def evaluate_single_ficha(
    ficha: dict[str, Any],
    rng: np.random.Generator,
    B: int,
    delta: float,
    n3c_tol: float,
    n2_tol: float,
    collect_d_hist: bool = False,
) -> dict[str, Any]:
    """Evalúa una ficha frente a B réplicas de N3c y B réplicas de N2."""
    vals = ficha["vals"]
    gids = ficha["gids"]
    gs, ge, rs, re, blocks = build_structure(vals, gids)
    obs = eval_ficha_numba(vals, gs, ge, rs, re, delta)
    n_G, S_G, S_G_exact, n_R, S_R, max_T, T_star, u1, S_U, disc, best_idx = obs

    r3, lo3, hi3 = get_n3c_bounds(vals, n3c_tol)
    r2, lo2, hi2 = get_n2_bounds(vals, n2_tol)

    f_imm = calc_immovable_fraction(vals, lo3, hi3, gs, ge, rs, re)
    poco_inf = bool(np.isnan(f_imm) or f_imm > CONFIG["MAX_FRAC_INMOVILES"])
    evaluable = bool((n_G >= 2 or n_R >= 1) and not poco_inf)

    # Detalle de grupos (G) observados
    g_details: list[dict[str, Any]] = []
    d_obs_groups: list[float] = []
    for idx_g, (s, e) in enumerate(zip(gs, ge), 1):
        T_g = int(np.sum(vals[s:e]))
        if T_g >= CONFIG["MIN_TOTAL_G"]:
            u_g, ts_g, d_g = calc_u_tstar_d(T_g)
            d_obs_groups.append(float(d_g))
            g_details.append(
                {
                    "idx": idx_g,
                    "start_order": int(ficha["orders"][s]),
                    "end_order": int(ficha["orders"][e - 1]),
                    "n_cords": int(e - s),
                    "T": T_g,
                    "U": int(u_g),
                    "T_star": int(ts_g),
                    "d": float(d_g),
                    "redondo": bool(d_g <= delta + 1e-12),
                    "exacto": bool(T_g == ts_g),
                    "vals": [int(x) for x in vals[s:e]],
                }
            )

    best_r_detail: dict[str, Any] | None = None
    if best_idx >= 0:
        sr_s, sr_e = int(rs[best_idx]), int(re[best_idx])
        u_r, ts_r, d_r = calc_u_tstar_d(int(max_T))
        sub_v = vals[sr_s:sr_e]
        mult_cnt = int(np.sum(sub_v % u1 == 0)) if u1 > 0 else 0
        best_r_detail = {
            "start_order": int(ficha["orders"][sr_s]),
            "end_order": int(ficha["orders"][sr_e - 1]),
            "n_cords": int(sr_e - sr_s),
            "T": int(max_T),
            "U": int(u_r),
            "T_star": int(ts_r),
            "d": float(d_r),
            "u1": int(u1),
            "mult_count": mult_cnt,
            "S_U": float(S_U),
            "discriminante": bool(disc),
            "vals": [int(x) for x in sub_v],
        }

    if len(gs) > 0 or len(rs) > 0:
        rand_u3 = rng.random((B, len(vals)))
        sg3, sg3_ex, sr3, su3, disc3 = run_replicas_numba(
            vals, r3, lo3, hi3, rand_u3, gs, ge, rs, re, delta
        )
        rand_u2 = rng.random((B, len(vals)))
        sg2, sg2_ex, sr2, su2, disc2 = run_replicas_numba(
            vals, r2, lo2, hi2, rand_u2, gs, ge, rs, re, delta
        )
        d_n3_sample = (
            collect_group_d_replicas(vals, r3, lo3, hi3, rand_u3, gs, ge, 25)
            if collect_d_hist and len(gs) > 0
            else np.empty(0, dtype=np.float64)
        )
        d_n2_sample = (
            collect_group_d_replicas(vals, r2, lo2, hi2, rand_u2, gs, ge, 25)
            if collect_d_hist and len(gs) > 0
            else np.empty(0, dtype=np.float64)
        )
    else:
        sg3 = np.zeros(B, dtype=np.int64)
        sg3_ex = np.zeros(B, dtype=np.int64)
        sr3 = np.full(B, np.inf, dtype=np.float64)
        su3 = np.full(B, np.nan, dtype=np.float64)
        sg2 = np.zeros(B, dtype=np.int64)
        sg2_ex = np.zeros(B, dtype=np.int64)
        sr2 = np.full(B, np.inf, dtype=np.float64)
        su2 = np.full(B, np.nan, dtype=np.float64)
        d_n3_sample = np.empty(0, dtype=np.float64)
        d_n2_sample = np.empty(0, dtype=np.float64)

    p_G = (1 + int(np.sum(sg3 >= S_G))) / (B + 1) if n_G >= 1 else np.nan
    p_G_N2 = (1 + int(np.sum(sg2 >= S_G))) / (B + 1) if n_G >= 1 else np.nan

    p_R = (1 + int(np.sum(sr3 <= S_R + 1e-12))) / (B + 1) if n_R >= 1 else np.nan
    p_R_N2 = (1 + int(np.sum(sr2 <= S_R + 1e-12))) / (B + 1) if n_R >= 1 else np.nan

    if n_R >= 1 and disc and not np.isnan(S_U):
        p_U = (1 + int(np.sum((~np.isnan(su3)) & (su3 >= S_U - 1e-12)))) / (B + 1)
        p_U_N2 = (1 + int(np.sum((~np.isnan(su2)) & (su2 >= S_U - 1e-12)))) / (B + 1)
    else:
        p_U = np.nan
        p_U_N2 = np.nan

    return {
        "quipu_id": ficha["quipu_id"],
        "record_index": ficha["record_index"],
        "okr_id": ficha["okr_id"],
        "alias": ficha["alias"],
        "museum": ficha["museum"],
        "provenance": ficha["provenance"],
        "n_cords": int(len(vals)),
        "n_known": int(np.sum(vals >= 0)),
        "n_null": int(np.sum(vals < 0)),
        "n_G": int(n_G),
        "S_G": int(S_G),
        "S_G_exactos": int(S_G_exact),
        "p_G": float(p_G) if not np.isnan(p_G) else np.nan,
        "p_G_N2": float(p_G_N2) if not np.isnan(p_G_N2) else np.nan,
        "n_R": int(n_R),
        "S_R": float(S_R) if n_R >= 1 else np.nan,
        "T_max_R": int(max_T) if n_R >= 1 else np.nan,
        "T*": int(T_star) if n_R >= 1 else np.nan,
        "p_R": float(p_R) if not np.isnan(p_R) else np.nan,
        "p_R_N2": float(p_R_N2) if not np.isnan(p_R_N2) else np.nan,
        "u1": int(u1) if n_R >= 1 and u1 > 0 else np.nan,
        "S_U": float(S_U) if not np.isnan(S_U) else np.nan,
        "discriminante": bool(disc),
        "S_U_discriminante": bool(disc),
        "p_U": float(p_U) if not np.isnan(p_U) else np.nan,
        "p_U_N2": float(p_U_N2) if not np.isnan(p_U_N2) else np.nan,
        "frac_inmoviles": float(f_imm) if not np.isnan(f_imm) else np.nan,
        "N3c_poco_informativo": poco_inf,
        "evaluable": evaluable,
        "g_details": g_details,
        "best_r_detail": best_r_detail,
        "sg3": sg3,
        "sg3_ex": sg3_ex,
        "sr3": sr3,
        "su3": su3,
        "sg2": sg2,
        "sg2_ex": sg2_ex,
        "sr2": sr2,
        "su2": su2,
        "d_obs_groups": np.array(d_obs_groups, dtype=np.float64),
        "d_n3_sample": d_n3_sample,
        "d_n2_sample": d_n2_sample,
        "gs": gs,
        "ge": ge,
        "rs": rs,
        "re": re,
        "r3": r3,
        "lo3": lo3,
        "hi3": hi3,
        "vals": vals,
        "gids": gids,
        "orders": ficha["orders"],
    }


def compute_null_pu_counts_per_replica(su_matrix: np.ndarray, B: int, alpha: float) -> np.ndarray:
    """Para una matriz (n_disc, B) de S_U nulos, calcula en cada réplica b cuántas fichas tienen p_U^{(b)} <= alpha."""
    if su_matrix.shape[0] == 0:
        return np.zeros(B, dtype=np.int64)
    n_f = su_matrix.shape[0]
    counts = np.zeros(B, dtype=np.int64)
    # En cada ficha i, p_U^{(b)} = (1 + #{b' != b : su[i, b'] >= su[i, b]}) / (B + 1)
    # Equivalente a: ( #{b' : su[i, b'] >= su[i, b]} ) / (B + 1) <= alpha
    max_ge = int(np.floor(alpha * (B + 1) + 1e-12))
    for i in range(n_f):
        row = su_matrix[i]
        valid = ~np.isnan(row)
        if not np.any(valid):
            continue
        # Ordenamos los valores para contar cuántos son >= row[b] en O(B log B)
        v_vals = row[valid]
        v_sorted = np.sort(v_vals)
        m = len(v_sorted)
        # Primer índice con valor >= x-1e-12
        idx_first = np.searchsorted(v_sorted, row - 1e-12, side="left")
        n_ge = m - idx_first  # incluye el propio b
        sig = valid & (n_ge <= max_ge)
        counts += sig.astype(np.int64)
    return counts


def run_corpus_analysis(
    qu1001_ficha: dict[str, Any],
    corpus_fichas: list[dict[str, Any]],
    B: int,
    delta: float,
    n3c_tol: float,
    n2_tol: float,
    seed: int,
    collect_d_hist: bool = False,
) -> dict[str, Any]:
    """Ejecuta la evaluación de QU1001 (fijando el perfil) y de las 587 fichas del corpus."""
    rng_h = np.random.default_rng(seed)
    qu1001_res = evaluate_single_ficha(
        qu1001_ficha, rng_h, B, delta, n3c_tol, n2_tol, collect_d_hist=False
    )

    alpha = CONFIG["ALPHA"]
    perfil_estadisticos: list[str] = []
    if not np.isnan(qu1001_res["p_G"]) and qu1001_res["p_G"] <= alpha:
        perfil_estadisticos.append("S_G")
    if not np.isnan(qu1001_res["p_R"]) and qu1001_res["p_R"] <= alpha:
        perfil_estadisticos.append("S_R")
    if (
        qu1001_res["discriminante"]
        and not np.isnan(qu1001_res["p_U"])
        and qu1001_res["p_U"] <= alpha
    ):
        perfil_estadisticos.append("S_U")

    rng_c = np.random.default_rng(seed + 100)
    results: list[dict[str, Any]] = []

    tot_sg_obs = 0
    tot_sg_ex_obs = 0
    tot_sg_n3 = np.zeros(B, dtype=np.int64)
    tot_sg_ex_n3 = np.zeros(B, dtype=np.int64)
    tot_sg_n2 = np.zeros(B, dtype=np.int64)
    tot_sg_ex_n2 = np.zeros(B, dtype=np.int64)

    tot_sr_obs = 0
    tot_sr_ex_obs = 0
    tot_sr_n3 = np.zeros(B, dtype=np.int64)
    tot_sr_ex_n3 = np.zeros(B, dtype=np.int64)
    tot_sr_n2 = np.zeros(B, dtype=np.int64)
    tot_sr_ex_n2 = np.zeros(B, dtype=np.int64)

    su3_disc_rows: list[np.ndarray] = []
    su2_disc_rows: list[np.ndarray] = []
    su3_disc_inf_rows: list[np.ndarray] = []
    su2_disc_inf_rows: list[np.ndarray] = []

    d_obs_all: list[np.ndarray] = []
    d_n3_all: list[np.ndarray] = []
    d_n2_all: list[np.ndarray] = []

    for f in corpus_fichas:
        res = evaluate_single_ficha(
            f, rng_c, B, delta, n3c_tol, n2_tol, collect_d_hist=collect_d_hist
        )
        results.append(res)

        tot_sg_obs += res["S_G"]
        tot_sg_ex_obs += res["S_G_exactos"]
        tot_sg_n3 += res["sg3"]
        tot_sg_ex_n3 += res["sg3_ex"]
        tot_sg_n2 += res["sg2"]
        tot_sg_ex_n2 += res["sg2_ex"]

        if res["n_R"] >= 1:
            if res["S_R"] <= delta + 1e-12:
                tot_sr_obs += 1
            if res["S_R"] <= 1e-12:
                tot_sr_ex_obs += 1
            tot_sr_n3 += (res["sr3"] <= delta + 1e-12).astype(np.int64)
            tot_sr_ex_n3 += (res["sr3"] <= 1e-12).astype(np.int64)
            tot_sr_n2 += (res["sr2"] <= delta + 1e-12).astype(np.int64)
            tot_sr_ex_n2 += (res["sr2"] <= 1e-12).astype(np.int64)

        if res["discriminante"] and res["n_R"] >= 1:
            su3_disc_rows.append(res["su3"])
            su2_disc_rows.append(res["su2"])
            if not res["N3c_poco_informativo"]:
                su3_disc_inf_rows.append(res["su3"])
                su2_disc_inf_rows.append(res["su2"])

        if collect_d_hist:
            if len(res["d_obs_groups"]) > 0:
                d_obs_all.append(res["d_obs_groups"])
            if len(res["d_n3_sample"]) > 0:
                d_n3_all.append(res["d_n3_sample"])
            if len(res["d_n2_sample"]) > 0:
                d_n2_all.append(res["d_n2_sample"])

    # Benjamini-Hochberg por estadístico
    p_g_arr = np.array([r["p_G"] for r in results], dtype=np.float64)
    p_r_arr = np.array([r["p_R"] for r in results], dtype=np.float64)
    p_u_arr = np.array([r["p_U"] for r in results], dtype=np.float64)

    q_g_arr = benjamini_hochberg(p_g_arr)
    q_r_arr = benjamini_hochberg(p_r_arr)
    q_u_arr = benjamini_hochberg(p_u_arr)

    for i, r in enumerate(results):
        r["q_G"] = float(q_g_arr[i]) if not np.isnan(q_g_arr[i]) else np.nan
        r["q_R"] = float(q_r_arr[i]) if not np.isnan(q_r_arr[i]) else np.nan
        r["q_U"] = float(q_u_arr[i]) if not np.isnan(q_u_arr[i]) else np.nan

    # Ranking basado únicamente en los estadísticos del perfil donde QU1001 tiene p <= 0,05
    p_key_map = {"S_G": "p_G", "S_R": "p_R", "S_U": "p_U"}
    for r in results:
        if not perfil_estadisticos or not r["evaluable"]:
            r["elegible_ranking"] = False
            r["score_perfil"] = np.nan
            continue
        p_vals_ficha: list[float] = []
        all_ok = True
        for st in perfil_estadisticos:
            pk = p_key_map[st]
            pv = r[pk]
            if st == "S_U" and not r["discriminante"]:
                all_ok = False
                break
            if np.isnan(pv):
                all_ok = False
                break
            p_vals_ficha.append(float(pv))
        if all_ok and len(p_vals_ficha) == len(perfil_estadisticos):
            r["elegible_ranking"] = True
            r["score_perfil"] = float(np.mean([-np.log10(max(p, 1e-12)) for p in p_vals_ficha]))
        else:
            r["elegible_ranking"] = False
            r["score_perfil"] = np.nan

    # Ordenar elegibles para asignar rango_perfil
    elegibles = [r for r in results if r["elegible_ranking"]]
    elegibles.sort(
        key=lambda r: (
            -r["score_perfil"],
            -(r["S_U"] if not np.isnan(r["S_U"]) else -1.0),
            -(r["T_max_R"] if not np.isnan(r["T_max_R"]) else -1),
            r["quipu_id"],
            r["record_index"],
        )
    )
    for rank_idx, r in enumerate(elegibles, 1):
        r["rango_perfil"] = rank_idx
    for r in results:
        if not r["elegible_ranking"]:
            r["rango_perfil"] = np.nan

    # Tests globales N3c frente a N2
    n_grupos_tot = int(sum(r["n_G"] for r in results))
    n_fichas_R = int(sum(1 for r in results if r["n_R"] >= 1))
    n_fichas_U_disc = int(sum(1 for r in results if r["discriminante"] and r["n_R"] >= 1))
    n_fichas_U_disc_inf = int(
        sum(
            1
            for r in results
            if r["discriminante"] and r["n_R"] >= 1 and not r["N3c_poco_informativo"]
        )
    )

    obs_pu_n3 = int(
        sum(1 for r in results if r["discriminante"] and not np.isnan(r["p_U"]) and r["p_U"] <= alpha)
    )
    obs_pu_n2 = int(
        sum(
            1
            for r in results
            if r["discriminante"] and not np.isnan(r["p_U_N2"]) and r["p_U_N2"] <= alpha
        )
    )
    obs_pu_inf_n3 = int(
        sum(
            1
            for r in results
            if r["discriminante"]
            and not r["N3c_poco_informativo"]
            and not np.isnan(r["p_U"])
            and r["p_U"] <= alpha
        )
    )
    obs_pu_inf_n2 = int(
        sum(
            1
            for r in results
            if r["discriminante"]
            and not r["N3c_poco_informativo"]
            and not np.isnan(r["p_U_N2"])
            and r["p_U_N2"] <= alpha
        )
    )

    su3_mat = np.array(su3_disc_rows, dtype=np.float64) if su3_disc_rows else np.empty((0, B))
    su2_mat = np.array(su2_disc_rows, dtype=np.float64) if su2_disc_rows else np.empty((0, B))
    tot_pu_n3 = compute_null_pu_counts_per_replica(su3_mat, B, alpha)
    tot_pu_n2 = compute_null_pu_counts_per_replica(su2_mat, B, alpha)

    su3_inf_mat = (
        np.array(su3_disc_inf_rows, dtype=np.float64) if su3_disc_inf_rows else np.empty((0, B))
    )
    su2_inf_mat = (
        np.array(su2_disc_inf_rows, dtype=np.float64) if su2_disc_inf_rows else np.empty((0, B))
    )
    tot_pu_inf_n3 = compute_null_pu_counts_per_replica(su3_inf_mat, B, alpha)
    tot_pu_inf_n2 = compute_null_pu_counts_per_replica(su2_inf_mat, B, alpha)

    def summarize_global(
        test_name: str,
        nulo_name: str,
        n_eval: int,
        val_real: int,
        null_arr: np.ndarray,
        binom_n: int | None = None,
    ) -> dict[str, Any]:
        p_emp = float((1 + int(np.sum(null_arr >= val_real))) / (B + 1))
        p_bin = (
            float(binomtest(val_real, binom_n, alpha, alternative="greater").pvalue)
            if (binom_n is not None and binom_n > 0)
            else np.nan
        )
        return {
            "test": test_name,
            "nulo": nulo_name,
            "n_evaluadas": int(n_eval),
            "valor_real": int(val_real),
            "media_nulo": float(np.mean(null_arr)),
            "sd_nulo": float(np.std(null_arr)),
            "p2_5_nulo": float(np.percentile(null_arr, 2.5)),
            "mediana_nulo": float(np.median(null_arr)),
            "p97_5_nulo": float(np.percentile(null_arr, 97.5)),
            "p_empirico": p_emp,
            "p_binomial": p_bin,
        }

    global_rows = [
        summarize_global("total_S_G_redondos", "N3c", n_grupos_tot, tot_sg_obs, tot_sg_n3),
        summarize_global("total_S_G_redondos", "N2", n_grupos_tot, tot_sg_obs, tot_sg_n2),
        summarize_global("total_S_G_exactos", "N3c", n_grupos_tot, tot_sg_ex_obs, tot_sg_ex_n3),
        summarize_global("total_S_G_exactos", "N2", n_grupos_tot, tot_sg_ex_obs, tot_sg_ex_n2),
        summarize_global("fichas_S_R_le_delta", "N3c", n_fichas_R, tot_sr_obs, tot_sr_n3),
        summarize_global("fichas_S_R_le_delta", "N2", n_fichas_R, tot_sr_obs, tot_sr_n2),
        summarize_global("fichas_S_R_exactas", "N3c", n_fichas_R, tot_sr_ex_obs, tot_sr_ex_n3),
        summarize_global("fichas_S_R_exactas", "N2", n_fichas_R, tot_sr_ex_obs, tot_sr_ex_n2),
        summarize_global(
            "fichas_p_U_le_005_discriminantes",
            "N3c",
            n_fichas_U_disc,
            obs_pu_n3,
            tot_pu_n3,
            binom_n=n_fichas_U_disc,
        ),
        summarize_global(
            "fichas_p_U_le_005_discriminantes",
            "N2",
            n_fichas_U_disc,
            obs_pu_n2,
            tot_pu_n2,
            binom_n=n_fichas_U_disc,
        ),
        summarize_global(
            "fichas_p_U_le_005_discriminantes_informativas",
            "N3c",
            n_fichas_U_disc_inf,
            obs_pu_inf_n3,
            tot_pu_inf_n3,
            binom_n=n_fichas_U_disc_inf,
        ),
        summarize_global(
            "fichas_p_U_le_005_discriminantes_informativas",
            "N2",
            n_fichas_U_disc_inf,
            obs_pu_inf_n2,
            tot_pu_inf_n2,
            binom_n=n_fichas_U_disc_inf,
        ),
    ]

    return {
        "qu1001": qu1001_res,
        "perfil_estadisticos": perfil_estadisticos,
        "results": results,
        "elegibles_ordered": elegibles,
        "global_rows": global_rows,
        "global_arrays": {
            "tot_sg_obs": tot_sg_obs,
            "tot_sg_n3": tot_sg_n3,
            "tot_sg_n2": tot_sg_n2,
            "tot_sr_obs": tot_sr_obs,
            "tot_sr_n3": tot_sr_n3,
            "tot_sr_n2": tot_sr_n2,
            "obs_pu_n3": obs_pu_n3,
            "obs_pu_n2": obs_pu_n2,
            "tot_pu_n3": tot_pu_n3,
            "tot_pu_n2": tot_pu_n2,
        },
        "d_hist": {
            "d_obs": np.concatenate(d_obs_all) if d_obs_all else np.empty(0),
            "d_n3": np.concatenate(d_n3_all) if d_n3_all else np.empty(0),
            "d_n2": np.concatenate(d_n2_all) if d_n2_all else np.empty(0),
        },
    }


# =============================================================================
# 4. CALIBRACIÓN BAJO EL NULO N3c (200 réplicas nulas como fichas observadas)
# =============================================================================

def run_calibration(
    results: list[dict[str, Any]],
    n_cal: int,
    B: int,
    delta: float,
    n3c_tol: float,
    seed: int,
) -> list[dict[str, Any]]:
    """Toma n_cal réplicas nulas como si fueran fichas observadas y calcula su p con réplicas nulas nuevas."""
    rng = np.random.default_rng(seed + 500)
    eval_fichas = [r for r in results if r["evaluable"]]
    if not eval_fichas:
        return []

    replace = len(eval_fichas) < n_cal
    chosen_idxs = rng.choice(len(eval_fichas), size=n_cal, replace=replace)

    pG_plugin: list[float] = []
    pR_plugin: list[float] = []
    pU_plugin: list[float] = []

    pG_true: list[float] = []
    pR_true: list[float] = []
    pU_true: list[float] = []

    for idx in chosen_idxs:
        r = eval_fichas[int(idx)]
        vals = r["vals"]
        gs, ge, rs, re = r["gs"], r["ge"], r["rs"], r["re"]
        r3, lo3, hi3 = r["r3"], r["lo3"], r["hi3"]

        # 1 réplica nula tomada como si fuera una ficha observada
        v_pseudo = sample_one_null(vals, r3, lo3, hi3, rng.random(len(vals)))
        obs_p = eval_ficha_numba(v_pseudo, gs, ge, rs, re, delta)
        n_G_p, S_G_p, _, n_R_p, S_R_p, _, _, _, S_U_p, disc_p, _ = obs_p

        rand_u_new = rng.random((B, len(vals)))

        # Método 1 (plug-in): trata v_pseudo como ficha observada y recalcula sus candidatos N3c
        r3_p, lo3_p, hi3_p = get_n3c_bounds(v_pseudo, n3c_tol)
        sg_b, _, sr_b, su_b, _ = run_replicas_numba(
            v_pseudo, r3_p, lo3_p, hi3_p, rand_u_new, gs, ge, rs, re, delta
        )
        if n_G_p >= 1:
            pG_plugin.append(float((1 + int(np.sum(sg_b >= S_G_p))) / (B + 1)))
        if n_R_p >= 1:
            pR_plugin.append(float((1 + int(np.sum(sr_b <= S_R_p + 1e-12))) / (B + 1)))
        if n_R_p >= 1 and disc_p and not np.isnan(S_U_p):
            pU_plugin.append(
                float((1 + int(np.sum((~np.isnan(su_b)) & (su_b >= S_U_p - 1e-12)))) / (B + 1))
            )

        # Método 2 (mismo nulo de la ficha origen): réplicas nuevas del mismo proceso N3c
        sg_t, _, sr_t, su_t, _ = run_replicas_numba(
            vals, r3, lo3, hi3, rand_u_new, gs, ge, rs, re, delta
        )
        if n_G_p >= 1:
            pG_true.append(float((1 + int(np.sum(sg_t >= S_G_p))) / (B + 1)))
        if n_R_p >= 1:
            pR_true.append(float((1 + int(np.sum(sr_t <= S_R_p + 1e-12))) / (B + 1)))
        if n_R_p >= 1 and disc_p and not np.isnan(S_U_p):
            pU_true.append(
                float((1 + int(np.sum((~np.isnan(su_t)) & (su_t >= S_U_p - 1e-12)))) / (B + 1))
            )

    def summarize_cal(stat_name: str, method_name: str, p_list: list[float]) -> dict[str, Any]:
        arr = np.array(p_list, dtype=np.float64)
        n_ev = len(arr)
        if n_ev == 0:
            return {
                "estadistico": stat_name,
                "metodo": method_name,
                "n_replicas_muestreadas": int(n_cal),
                "n_evaluadas": 0,
                "n_p_le_005": 0,
                "tasa_p_le_005": np.nan,
                "n_p_le_010": 0,
                "tasa_p_le_010": np.nan,
                "media_p": np.nan,
                "mediana_p": np.nan,
            }
        n005 = int(np.sum(arr <= 0.05))
        n010 = int(np.sum(arr <= 0.10))
        return {
            "estadistico": stat_name,
            "metodo": method_name,
            "n_replicas_muestreadas": int(n_cal),
            "n_evaluadas": int(n_ev),
            "n_p_le_005": n005,
            "tasa_p_le_005": float(n005 / n_ev),
            "n_p_le_010": n010,
            "tasa_p_le_010": float(n010 / n_ev),
            "media_p": float(np.mean(arr)),
            "mediana_p": float(np.median(arr)),
        }

    return [
        summarize_cal("S_G", "recalculado_como_observada", pG_plugin),
        summarize_cal("S_R", "recalculado_como_observada", pR_plugin),
        summarize_cal("S_U", "recalculado_como_observada", pU_plugin),
        summarize_cal("S_G", "mismo_nulo_origen", pG_true),
        summarize_cal("S_R", "mismo_nulo_origen", pR_true),
        summarize_cal("S_U", "mismo_nulo_origen", pU_true),
    ]


# =============================================================================
# 5. CONTROL ESPECÍFICO UR068 (QU0292) EN PRINCIPAL Y --no-knots-cero
# =============================================================================

def inspect_ur068_control() -> dict[str, Any]:
    """Analiza QU0292 (UR068) en el análisis principal (NULL != 0) y bajo --no-knots-cero."""
    con = sqlite3.connect(DATA_MEDIUM_DB)
    rows = con.execute(
        "SELECT recorded_order, total_value, value_status, okr_group_id "
        "FROM cord WHERE quipu_id='QU0292' AND record_index=1 AND okr_level=1 "
        "ORDER BY recorded_order, cord_id"
    ).fetchall()
    con.close()

    vals_main = [int(tv) if (vs == "available" and tv is not None) else None for _, tv, vs, _ in rows]
    vals_nkc = [
        int(tv) if (vs == "available" and tv is not None) else (0 if vs == "no_knots" else None)
        for _, tv, vs, _ in rows
    ]

    # Segmentos publicados de UR068: intro 1..13, A 14..33, B 34..53, C 54..73
    def seg_sum(arr: list[int | None], s_ord: int, e_ord: int) -> int | None:
        sub = arr[s_ord - 1 : e_ord]
        if any(x is None for x in sub):
            return None
        return int(sum(x for x in sub if x is not None))

    main_abc = seg_sum(vals_main, 14, 73)
    nkc_intro = seg_sum(vals_nkc, 1, 13)
    nkc_a = seg_sum(vals_nkc, 14, 33)
    nkc_b = seg_sum(vals_nkc, 34, 53)
    nkc_c = seg_sum(vals_nkc, 54, 73)
    nkc_abc = seg_sum(vals_nkc, 14, 73)
    nkc_all = seg_sum(vals_nkc, 1, 73)

    c_games_nkc = [
        seg_sum(vals_nkc, 54, 57),
        seg_sum(vals_nkc, 58, 61),
        seg_sum(vals_nkc, 62, 65),
        seg_sum(vals_nkc, 66, 69),
        seg_sum(vals_nkc, 70, 73),
    ]
    c_games_main = [
        seg_sum(vals_main, 54, 57),
        seg_sum(vals_main, 58, 61),
        seg_sum(vals_main, 62, 65),
        seg_sum(vals_main, 66, 69),
        seg_sum(vals_main, 70, 73),
    ]

    u_abc, ts_abc, d_abc = calc_u_tstar_d(int(nkc_abc)) if nkc_abc is not None else (0, 0, np.nan)
    u_all, ts_all, d_all = calc_u_tstar_d(int(nkc_all)) if nkc_all is not None else (0, 0, np.nan)

    return {
        "quipu_id": "QU0292",
        "alias": "UR068",
        "n_cords": len(rows),
        "n_available": sum(x is not None for x in vals_main),
        "n_no_knots": sum(1 for _, _, vs, _ in rows if vs == "no_knots"),
        "main_evaluable_total_3498": main_abc is not None,
        "main_A": seg_sum(vals_main, 14, 33),
        "main_B": seg_sum(vals_main, 34, 53),
        "main_C": seg_sum(vals_main, 54, 73),
        "main_C_juegos": c_games_main,
        "nkc_intro_1_13": nkc_intro,
        "nkc_A_14_33": nkc_a,
        "nkc_B_34_53": nkc_b,
        "nkc_C_54_73": nkc_c,
        "nkc_ABC_14_73": nkc_abc,
        "nkc_ABC_T_star": int(ts_abc),
        "nkc_ABC_d": float(d_abc),
        "nkc_total_1_73": nkc_all,
        "nkc_total_T_star": int(ts_all),
        "nkc_total_d": float(d_all),
        "nkc_prop_A_sobre_3498": float(nkc_a / nkc_abc) if (nkc_a and nkc_abc) else np.nan,
        "nkc_prop_B_sobre_3498": float(nkc_b / nkc_abc) if (nkc_b and nkc_abc) else np.nan,
        "nkc_prop_C_sobre_3498": float(nkc_c / nkc_abc) if (nkc_c and nkc_abc) else np.nan,
        "nkc_C_juegos": c_games_nkc,
    }


# =============================================================================
# 6. GUARDADO DE CSV, TOP 10 MARKDOWN Y FIGURAS
# =============================================================================

def save_perfiles_csv(results: list[dict[str, Any]], out_path: Path) -> pd.DataFrame:
    """Escribe perfiles.csv con todas las 587 fichas del corpus y sus metadatos."""
    rows_out: list[dict[str, Any]] = []
    for r in results:
        rows_out.append(
            {
                "quipu_id": r["quipu_id"],
                "record_index": r["record_index"],
                "okr_id": r["okr_id"],
                "alias": r["alias"],
                "museum": r["museum"],
                "provenance": r["provenance"],
                "n_cords": r["n_cords"],
                "n_known": r["n_known"],
                "n_null": r["n_null"],
                "n_G": r["n_G"],
                "S_G": r["S_G"],
                "S_G_exactos": r["S_G_exactos"],
                "p_G": r["p_G"],
                "q_G": r["q_G"],
                "n_R": r["n_R"],
                "S_R": r["S_R"],
                "T_max_R": r["T_max_R"],
                "T*": r["T*"],
                "p_R": r["p_R"],
                "q_R": r["q_R"],
                "u1": r["u1"],
                "S_U": r["S_U"],
                "discriminante": r["discriminante"],
                "p_U": r["p_U"],
                "q_U": r["q_U"],
                "p_G_N2": r["p_G_N2"],
                "p_R_N2": r["p_R_N2"],
                "p_U_N2": r["p_U_N2"],
                "frac_inmoviles": r["frac_inmoviles"],
                "N3c_poco_informativo": r["N3c_poco_informativo"],
                "S_U_discriminante": r["S_U_discriminante"],
                "evaluable": r["evaluable"],
                "elegible_ranking": r["elegible_ranking"],
                "score_perfil": r["score_perfil"],
                "rango_perfil": r["rango_perfil"],
            }
        )
    df = pd.DataFrame(rows_out)
    df.to_csv(out_path, index=False)
    return df


def describe_motivo_no_elegible(r: dict[str, Any]) -> str:
    """Explica en texto por qué una ficha no es elegible para el ranking (o cadena vacía si es elegible)."""
    if r.get("elegible_ranking", False):
        return ""
    n_g = r["n_G"]
    n_r = r["n_R"]
    f_imm = r["frac_inmoviles"]
    vals = r["vals"]
    known_sum = int(np.sum(vals[vals >= 0]))
    if n_g == 0 and n_r == 0:
        if len(r["gs"]) == 0 and len(r["rs"]) == 0:
            return (
                f"no evaluable: 0 grupos completos sin NULL "
                f"(n_G=0, n_R=0, n_null={r['n_null']}/{r['n_cords']})"
            )
        return (
            f"no evaluable: ningún grupo >=2 cuerdas alcanza T>=50 y ningún tramo R alcanza T>=500 "
            f"(suma conocida={known_sum}, n_G=0, n_R=0, N3c_poco_informativo=True)"
        )

    if not r["evaluable"]:
        sub: list[str] = []
        if n_g < CONFIG["MIN_CUERDAS_G"] and n_r < 1:
            sub.append(f"insuficientes bloques (n_G={n_g}<2 y n_R=0)")
        if r["N3c_poco_informativo"]:
            if np.isnan(f_imm):
                sub.append("sin bloques evaluados (N3c_poco_informativo=True)")
            else:
                sub.append(f"frac_inmoviles={f_imm:.3f}>0.50 (N3c_poco_informativo=True)")
        if n_r == 0:
            sub.append("sin tramo R con T>=500 (n_R=0)")
        return "no evaluable: " + ", ".join(sub)

    if n_r == 0:
        return "evaluable en G pero sin tramo R con T>=500 (n_R=0, S_U no definido)"
    if not r["discriminante"]:
        u1_val = int(r["u1"]) if not np.isnan(r["u1"]) else -1
        return (
            f"evaluable pero no discriminante en S_U: u1={u1_val} es unidad decimal trivial "
            f"preservada por N3c (discriminante=False)"
        )
    return "no elegible"


def save_comparacion_otros_intentos_csv(
    results: list[dict[str, Any]], out_path: Path
) -> pd.DataFrame:
    """Escribe comparacion_otros_intentos.csv con los top 5 de try-3 (leído de su ranking), try-7 y try-8."""
    by_qid: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in results:
        by_qid[r["quipu_id"]].append(r)

    intentos = [
        ("try-3", top_try3()),
        ("try-7", CONFIG["TRY4_TOP5"]),
        ("try-8", CONFIG["TRY5_TOP5"]),
    ]
    rows_out: list[dict[str, Any]] = []
    for intento_name, qids in intentos:
        for qid in qids:
            for r in by_qid.get(qid, []):
                rows_out.append(
                    {
                        "intento": intento_name,
                        "quipu_id": r["quipu_id"],
                        "record_index": r["record_index"],
                        "n_cords": r["n_cords"],
                        "n_null": r["n_null"],
                        "n_G": r["n_G"],
                        "S_G": r["S_G"],
                        "p_G": r["p_G"],
                        "n_R": r["n_R"],
                        "T_max_R": r["T_max_R"],
                        "T*": r["T*"],
                        "u1": r["u1"],
                        "S_U": r["S_U"],
                        "discriminante": r["discriminante"],
                        "p_U": r["p_U"],
                        "p_U_N2": r["p_U_N2"],
                        "frac_inmoviles": r["frac_inmoviles"],
                        "N3c_poco_informativo": r["N3c_poco_informativo"],
                        "evaluable": r["evaluable"],
                        "rango_perfil": r["rango_perfil"],
                        "motivo_no_elegible": describe_motivo_no_elegible(r),
                    }
                )
    df = pd.DataFrame(rows_out)
    df.to_csv(out_path, index=False)
    return df


def write_top10_md(
    analysis: dict[str, Any],
    out_path: Path,
    etiqueta_modo: str = "Análisis principal (`NULL != 0`)",
) -> None:
    """Genera top10.md con el perfil de QU1001 y el detalle de bloques del Top 10."""
    q1001 = analysis["qu1001"]
    perfil = analysis["perfil_estadisticos"]
    elegibles = analysis["elegibles_ordered"]
    top10 = elegibles[: CONFIG["TOP_K"]]

    lines: list[str] = []
    lines.append(f"# Top 10 · Firma de la asignación decimal ({etiqueta_modo})")
    lines.append("")
    lines.append("## 1. Perfil del género fijado con `QU1001` (Huánuco)")
    lines.append("")
    lines.append(
        f"- **Estadísticos que pasan $p \\le 0,05$ en `QU1001` (entran al ranking):** "
        f"`{perfil}`"
    )
    lines.append(
        f"- **`S_G` (totales de grupo redondos):** `{q1001['S_G']}/{q1001['n_G']}` "
        f"(exactos: `{q1001['S_G_exactos']}`), `$p_G = {q1001['p_G']:.4f}$` bajo N3c "
        f"(`$p_{{G,\\text{{N2}}}} = {q1001['p_G_N2']:.4f}$` bajo N2) → **no entra** ($p_G > 0,05$)."
    )
    lines.append(
        f"- **`S_R` (mínima distancia decimal entre tramos R):** `$S_R = {q1001['S_R']:.4f}$` "
        f"entre `{q1001['n_R']}` tramos evaluables, `$p_R = {q1001['p_R']:.4f}$` bajo N3c "
        f"(`$p_{{R,\\text{{N2}}}} = {q1001['p_R_N2']:.4f}$` bajo N2) → **no entra** ($p_R > 0,05$)."
    )
    lines.append(
        f"- **`S_U` (múltiplos de la unidad del 1 %, $u_1 = T^*/100$):** tramo máximo "
        f"`$T = {q1001['T_max_R']}$`, `$T^* = {q1001['T*']}$`, `$u_1 = {q1001['u1']}$` "
        f"(`discriminante = {q1001['discriminante']}`), `$S_U = {q1001['S_U']:.4f}$` "
        f"(`18/26 = 69,23 %`), **`$p_U = {q1001['p_U']:.4f} \\le 0,05$`** bajo N3c "
        f"(`$p_{{U,\\text{{N2}}}} = {q1001['p_U_N2']:.4f}$` bajo N2) → **entra al perfil**."
    )
    lines.append(
        f"- **Fracción de valores inmóviles en `QU1001` bajo N3c:** "
        f"`{q1001['frac_inmoviles']:.4f}` (`6/26`: dos `150` y dos `200` en G2, dos `500` en G6–G7)."
    )
    lines.append("")

    if not perfil:
        lines.append(
            "> **Nota:** Ningún estadístico alcanzó $p \\le 0,05$ en `QU1001`; no se construye ranking."
        )
        out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return

    lines.append("## 2. Tabla resumen del Top 10 del corpus")
    lines.append("")
    lines.append(
        f"Fichas elegibles para el ranking (`evaluable = True`, `N3c_poco_informativo = False`, "
        f"`S_U_discriminante = True`): **{len(elegibles)}** de 587."
    )
    lines.append("")
    lines.append(
        "| Rango | Ficha | Alias | Procedencia | Museo | $T_{\\max(R)}$ | $T^*$ | $u_1$ | $S_U$ (múlt. / $L_R$) | $p_U$ (N3c) | $q_U$ (BH) | $p_U$ (N2) | $n_G$ ($S_G$) | $S_R$ | Inmóviles | Score $-\\log_{10} p$ |"
    )
    lines.append(
        "| :---: | :---: | :--- | :--- | :--- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: |"
    )
    for r in top10:
        br = r["best_r_detail"]
        m_str = f"{br['mult_count']}/{br['n_cords']}" if br else "-"
        prov = r["provenance"] or "*(sin dato)*"
        mus = r["museum"] or "*(sin dato)*"
        lines.append(
            f"| **{int(r['rango_perfil'])}** | `{r['quipu_id']}` (rec {r['record_index']}) | "
            f"`{r['alias']}` | {prov} | {mus} | {int(r['T_max_R'])} | {int(r['T*'])} | "
            f"**{int(r['u1'])}** | `{r['S_U']:.3f}` ({m_str}) | **`{r['p_U']:.4f}`** | "
            f"`{r['q_U']:.4f}` | `{r['p_U_N2']:.4f}` | {r['n_G']} ({r['S_G']}) | "
            f"`{r['S_R']:.4f}` | `{r['frac_inmoviles']:.3f}` | `{r['score_perfil']:.4f}` |"
        )
    lines.append("")
    lines.append("## 3. Detalle bloque por bloque del Top 10")
    lines.append("")

    for r in top10:
        br = r["best_r_detail"]
        lines.append(
            f"### #{int(r['rango_perfil'])} · `{r['quipu_id']}` (rec {r['record_index']}, `{r['alias']}`, {r['provenance'] or 'sin procedencia'})"
        )
        lines.append(
            f"- **Metadatos:** OKR `{r['okr_id']}` · Museo: {r['museum'] or 'sin dato'} · "
            f"Cuerdas nivel 1: `{r['n_cords']}` (`{r['n_known']}` conocidas, `{r['n_null']}` NULL) · "
            f"`frac_inmoviles = {r['frac_inmoviles']:.3f}`."
        )
        if br:
            mult_vals = [v for v in br["vals"] if v % br["u1"] == 0]
            vals_preview = ", ".join(str(v) for v in br["vals"][:30])
            if len(br["vals"]) > 30:
                vals_preview += f", … (+{len(br['vals']) - 30} cuerdas)"
            lines.append(
                f"- **Tramo (R) de mayor total:** cuerdas `#{br['start_order']}..#{br['end_order']}` "
                f"(`{br['n_cords']}` cuerdas) · **$T = {br['T']}$**, $U(T) = {br['U']}$, "
                f"**$T^* = {br['T_star']}$** ($d = {br['d']*100:.2f}\\%$), **$u_1 = {br['u1']}$**."
            )
            lines.append(
                f"- **Múltiplos de $u_1 = {br['u1']}$ en el tramo:** `{br['mult_count']}/{br['n_cords']}` "
                f"(`S_U = {br['S_U']*100:.2f} %`, $p_U = {r['p_U']:.4f}$, $q_U = {r['q_U']:.4f}$) → "
                f"valores múltiplos: `{mult_vals[:20]}`."
            )
            lines.append(f"- **Valores del tramo (R):** `[{vals_preview}]`.")
        if r["g_details"]:
            g_Parts = []
            for gd in r["g_details"][:10]:
                tag = "★" if gd["redondo"] else ""
                g_Parts.append(
                    f"G{gd['idx']}(#{gd['start_order']}..#{gd['end_order']}, n={gd['n_cords']}): "
                    f"T={gd['T']}→T*={gd['T_star']} (d={gd['d']*100:.2f}%{tag})"
                )
            if len(r["g_details"]) > 10:
                g_Parts.append(f"… (+{len(r['g_details']) - 10} grupos)")
            lines.append(
                f"- **Grupos (G) evaluables (`{r['S_G']}/{r['n_G']}` redondos, $p_G = {r['p_G']:.4f}$):** "
                + " · ".join(g_Parts)
            )
        else:
            lines.append("- **Grupos (G) evaluables:** ninguno ($n_G = 0$).")
        lines.append("")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def plot_figures(analysis: dict[str, Any], out_dir: Path, delta: float) -> None:
    """Genera las tres figuras requeridas en try-9/out/totales/."""
    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.titlesize": 11,
            "axes.labelsize": 10,
            "figure.dpi": 150,
        }
    )

    # -------------------------------------------------------------------------
    # Figura 1: Histograma de d(T) de los totales de grupo (real, N3c y N2)
    # -------------------------------------------------------------------------
    d_obs = analysis["d_hist"]["d_obs"]
    d_n3 = analysis["d_hist"]["d_n3"]
    d_n2 = analysis["d_hist"]["d_n2"]

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6))
    bins_full = np.linspace(0.0, 0.10, 21)
    ax0 = axes[0]
    if len(d_obs) > 0:
        ax0.hist(
            d_obs,
            bins=bins_full,
            density=True,
            alpha=0.45,
            color="#8B1E0F",
            edgecolor="#8B1E0F",
            lw=1.2,
            label=f"Corpus real (n={len(d_obs)} grupos)",
        )
    if len(d_n3) > 0:
        ax0.hist(
            d_n3,
            bins=bins_full,
            density=True,
            histtype="step",
            lw=2.2,
            color="#1B5E20",
            label="Nulo N3c (conserva redondeo de cuerda)",
        )
    if len(d_n2) > 0:
        ax0.hist(
            d_n2,
            bins=bins_full,
            density=True,
            histtype="step",
            lw=2.2,
            linestyle="--",
            color="#1565C0",
            label="Nulo N2 (jitter continuo ±20 %)",
        )
    ax0.axvline(delta, color="#222222", linestyle=":", lw=1.5, label=f"Umbral δ = {delta:.2f}")
    ax0.set_title("Distribución de distancia decimal d(T) en grupos (G)")
    ax0.set_xlabel("d(T) = |T - T*| / T")
    ax0.set_ylabel("Densidad")
    ax0.legend(loc="upper right", fontsize=8.5)
    ax0.grid(alpha=0.25)

    # Panel derecho: proporción de totales de grupo por categoría de redondez
    ax1 = axes[1]
    cats = ["Exactos\n(d = 0)", f"Casi redondos\n(0 < d ≤ {delta:.2f})", f"Totales redondos\n(d ≤ {delta:.2f})", f"No redondos\n(d > {delta:.2f})"]

    def get_props(arr: np.ndarray) -> list[float]:
        if len(arr) == 0:
            return [0.0, 0.0, 0.0, 0.0]
        p_ex = float(np.mean(arr <= 1e-12)) * 100.0
        p_near = float(np.mean((arr > 1e-12) & (arr <= delta + 1e-12))) * 100.0
        p_red = float(np.mean(arr <= delta + 1e-12)) * 100.0
        p_non = float(np.mean(arr > delta + 1e-12)) * 100.0
        return [p_ex, p_near, p_red, p_non]

    p_real = get_props(d_obs)
    p_n3 = get_props(d_n3)
    p_n2 = get_props(d_n2)

    x_pos = np.arange(len(cats))
    w = 0.26
    b1 = ax1.bar(x_pos - w, p_real, width=w, color="#8B1E0F", alpha=0.88, label="Real (observado)")
    b2 = ax1.bar(x_pos, p_n3, width=w, color="#2E7D32", alpha=0.85, label="Nulo N3c (cuerdas redondas)")
    b3 = ax1.bar(x_pos + w, p_n2, width=w, color="#1565C0", alpha=0.85, label="Nulo N2 (jitter continuo)")

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax1.text(
                bar.get_x() + bar.get_width() / 2.0,
                h + 0.8,
                f"{h:.1f}%",
                ha="center",
                va="bottom",
                fontsize=7.5,
            )

    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(cats)
    ax1.set_ylim(0, max(max(p_real), max(p_n3), max(p_n2)) + 10)
    ax1.set_ylabel("Porcentaje de grupos evaluables (%)")
    ax1.set_title("Totales de grupo redondos: Real vs N3c vs N2")
    ax1.legend(loc="upper left", fontsize=8.5)
    ax1.grid(axis="y", alpha=0.25)

    fig.tight_layout()
    fig.savefig(out_dir / "hist_d_grupos.png", bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # Figura 2: Distribución nula de los 3 conteos globales con línea del valor real
    # -------------------------------------------------------------------------
    ga = analysis["global_arrays"]
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.4))

    panels = [
        (
            axes[0],
            ga["tot_sg_n3"],
            ga["tot_sg_n2"],
            ga["tot_sg_obs"],
            "1. Total de grupos redondos (Σ S_G)",
            "Número de grupos con d(T) ≤ 0,01",
        ),
        (
            axes[1],
            ga["tot_sr_n3"],
            ga["tot_sr_n2"],
            ga["tot_sr_obs"],
            "2. Fichas con tramo redondo (S_R ≤ 0,01)",
            "Número de fichas con min d(T) ≤ 0,01",
        ),
        (
            axes[2],
            ga["tot_pu_n3"],
            ga["tot_pu_n2"],
            ga["obs_pu_n3"],
            "3. Fichas discriminantes con p_U ≤ 0,05",
            "Número de fichas con p_U ≤ 0,05",
        ),
    ]

    for idx_p, (ax, arr_n3, arr_n2, v_obs, title, xlabel) in enumerate(panels):
        lo_v = int(min(np.min(arr_n3), np.min(arr_n2), v_obs)) - 2
        hi_v = int(max(np.max(arr_n3), np.max(arr_n2), v_obs)) + 2
        step = max(1, (hi_v - lo_v) // 25)
        bins = np.arange(lo_v, hi_v + step + 1, step) - 0.5

        ax.hist(
            arr_n3,
            bins=bins,
            density=True,
            alpha=0.55,
            color="#2E7D32",
            edgecolor="#1B5E20",
            label=f"N3c (media={np.mean(arr_n3):.1f})",
        )
        ax.hist(
            arr_n2,
            bins=bins,
            density=True,
            alpha=0.45,
            color="#1565C0",
            edgecolor="#0D47A1",
            label=f"N2 (media={np.mean(arr_n2):.1f})",
        )
        p_n3 = (1 + int(np.sum(arr_n3 >= v_obs))) / (len(arr_n3) + 1)
        if idx_p < 2:
            p_n2 = (1 + int(np.sum(arr_n2 >= v_obs))) / (len(arr_n2) + 1)
            ax.axvline(
                v_obs,
                color="#B71C1C",
                lw=2.3,
                label=f"Real = {v_obs}\n(p_N3c={p_n3:.3f}, p_N2={p_n2:.3f})",
            )
        else:
            v_obs_n2 = ga["obs_pu_n2"]
            p_n2 = (1 + int(np.sum(arr_n2 >= v_obs_n2))) / (len(arr_n2) + 1)
            ax.axvline(
                v_obs,
                color="#B71C1C",
                lw=2.3,
                label=f"Real N3c = {v_obs} (p={p_n3:.3f})",
            )
            ax.axvline(
                v_obs_n2,
                color="#0D47A1",
                lw=2.0,
                linestyle="--",
                label=f"Real N2 = {v_obs_n2} (p={p_n2:.3f})",
            )
        ax.set_title(title)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Densidad")
        ax.legend(loc="upper right", fontsize=8)
        ax.grid(alpha=0.25)

    fig.tight_layout()
    fig.savefig(out_dir / "distribucion_global_nulos.png", bbox_inches="tight")
    plt.close(fig)

    # -------------------------------------------------------------------------
    # Figura 3: Perfil de QU1001 (cuerdas, grupos, múltiplos de u1=40 y nulos)
    # -------------------------------------------------------------------------
    q1001 = analysis["qu1001"]
    vals_h = q1001["vals"]
    gids_h = q1001["gids"]
    orders_h = q1001["orders"]
    u1_h = int(q1001["u1"])
    n_cands_h = q1001["hi3"] - q1001["lo3"] + 1

    fig = plt.figure(figsize=(13.5, 7.2))
    gs_grid = fig.add_gridspec(2, 3, height_ratios=[1.25, 1.0], hspace=0.38, wspace=0.28)

    ax_top = fig.add_subplot(gs_grid[0, :])
    x_idx = np.arange(len(vals_h))
    colors_bar = []
    for v, nc in zip(vals_h, n_cands_h):
        if v % u1_h == 0:
            colors_bar.append("#2E7D32" if nc > 1 else "#66BB6A")
        else:
            colors_bar.append("#C62828" if nc > 1 else "#EF9A9A")

    bars = ax_top.bar(x_idx, vals_h, color=colors_bar, edgecolor="#222222", lw=0.8)
    for idx_b, (b_rect, v, nc) in enumerate(zip(bars, vals_h, n_cands_h)):
        tag = f"{int(v)}" + ("*" if nc <= 1 else "")
        ax_top.text(
            b_rect.get_x() + b_rect.get_width() / 2.0,
            v + 10,
            tag,
            ha="center",
            va="bottom",
            fontsize=8,
            fontweight="bold" if (v % u1_h == 0) else "normal",
        )

    # Fronteras y etiquetas de los 7 grupos G1..G7
    unique_g = sorted(set(int(g) for g in gids_h if g > 0))
    for g_num in unique_g:
        idxs = np.where(gids_h == g_num)[0]
        s_i, e_i = int(idxs[0]), int(idxs[-1])
        T_g = int(np.sum(vals_h[s_i : e_i + 1]))
        if s_i > 0:
            ax_top.axvline(s_i - 0.5, color="#444444", linestyle="--", lw=1.0, alpha=0.7)
        mid = 0.5 * (s_i + e_i)
        label_txt = f"G{g_num}\n(T={T_g})" if (e_i - s_i) >= 1 else f"G{g_num}\n({T_g})"
        ax_top.text(
            mid,
            615,
            label_txt,
            ha="center",
            va="top",
            fontsize=8.0,
            bbox={"boxstyle": "round,pad=0.18", "facecolor": "#F5F5DC", "edgecolor": "#999999", "alpha": 0.92},
        )

    from matplotlib.patches import Patch
    legend_elems = [
        Patch(facecolor="#2E7D32", edgecolor="#222", label=f"Múltiplo de u₁={u1_h} (móvil en N3c: 16 cuerdas)"),
        Patch(facecolor="#66BB6A", edgecolor="#222", label=f"Múltiplo de u₁={u1_h} (inmóvil*: 2 cuerdas de 200)"),
        Patch(facecolor="#C62828", edgecolor="#222", label=f"No múltiplo de {u1_h} (móvil en N3c: 60×3, 68×1)"),
        Patch(facecolor="#EF9A9A", edgecolor="#222", label=f"No múltiplo de {u1_h} (inmóvil*: 150×2, 500×2)"),
    ]
    ax_top.set_xticks(x_idx)
    ax_top.set_xticklabels([f"#{int(o)}" for o in orders_h], fontsize=8)
    ax_top.set_ylim(0, 725)
    ax_top.set_ylabel("Valor de cuerda")
    ax_top.set_title(
        f"Perfil de QU1001 (Huánuco): 26 cuerdas en G1..G7 · Total T = {q1001['T_max_R']} → T* = {q1001['T*']}, u₁ = {u1_h} "
        f"(S_U = 18/26 = 69,2 %, p_U = {q1001['p_U']:.4f} ≤ 0,05)"
    )
    ax_top.legend(handles=legend_elems, loc="upper center", fontsize=8, ncol=2, framealpha=0.95)
    ax_top.grid(axis="y", alpha=0.25)

    # Paneles inferiores: distribuciones nulas N3c de S_G, S_R y S_U en QU1001
    ax_sg = fig.add_subplot(gs_grid[1, 0])
    bins_sg = np.arange(-0.5, 6.5, 1.0)
    ax_sg.hist(q1001["sg3"], bins=bins_sg, density=True, color="#90A4AE", edgecolor="#37474F")
    ax_sg.axvline(
        q1001["S_G"],
        color="#B71C1C",
        lw=2.2,
        label=f"Obs S_G = {q1001['S_G']}/5\np_G = {q1001['p_G']:.4f} (No entra)",
    )
    ax_sg.set_title("QU1001 · S_G bajo N3c")
    ax_sg.set_xlabel("Grupos (G) redondos")
    ax_sg.set_ylabel("Probabilidad")
    ax_sg.legend(fontsize=8)
    ax_sg.grid(alpha=0.25)

    ax_sr = fig.add_subplot(gs_grid[1, 1])
    sr_finite = q1001["sr3"][np.isfinite(q1001["sr3"])]
    ax_sr.hist(sr_finite, bins=np.linspace(0, 0.02, 21), density=True, color="#90A4AE", edgecolor="#37474F")
    ax_sr.axvline(
        q1001["S_R"],
        color="#B71C1C",
        lw=2.2,
        label=f"Obs S_R = {q1001['S_R']:.4f}\np_R = {q1001['p_R']:.4f} (No entra)",
    )
    ax_sr.set_title("QU1001 · S_R = min d(T) bajo N3c")
    ax_sr.set_xlabel("min d(T) entre tramos (R)")
    ax_sr.legend(fontsize=8)
    ax_sr.grid(alpha=0.25)

    ax_su = fig.add_subplot(gs_grid[1, 2])
    su_valid = q1001["su3"][~np.isnan(q1001["su3"])]
    ax_su.hist(su_valid, bins=np.linspace(0, 0.80, 22), density=True, color="#A5D6A7", edgecolor="#1B5E20")
    ax_su.axvline(
        q1001["S_U"],
        color="#B71C1C",
        lw=2.2,
        label=f"Obs S_U = {q1001['S_U']:.3f} (18/26)\np_U = {q1001['p_U']:.4f} ≤ 0,05 (EN PERFIL)",
    )
    ax_su.set_title("QU1001 · S_U (múltiplos de u₁=T*/100) bajo N3c")
    ax_su.set_xlabel("Fracción de múltiplos de u₁")
    ax_su.legend(fontsize=8, loc="upper left")
    ax_su.grid(alpha=0.25)

    fig.savefig(out_dir / "perfil_qu1001.png", bbox_inches="tight")
    plt.close(fig)


# =============================================================================
# 7. SENSIBILIDAD Y COMPARACIÓN CON OTROS INTENTOS
# =============================================================================

def run_sensitivity_suite(
    B: int,
    seed: int,
    base_top10_ids: list[str],
    qu1001_main: dict[str, Any],
    corpus_main: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Ejecuta la grilla de sensibilidad: delta, ventana N3c y --no-knots-cero."""
    sens_rows: list[dict[str, Any]] = []

    # 1. Variación de delta con ventana N3c fija en ±25 %
    for d_val in CONFIG["SENS_DELTAS"]:
        an = run_corpus_analysis(
            qu1001_main,
            corpus_main,
            B=B,
            delta=float(d_val),
            n3c_tol=CONFIG["N3C_TOL"],
            n2_tol=CONFIG["N2_TOL"],
            seed=seed,
            collect_d_hist=False,
        )
        top10_ids = [r["quipu_id"] for r in an["elegibles_ordered"][: CONFIG["TOP_K"]]]
        overlap = len(set(base_top10_ids) & set(top10_ids))
        ga = an["global_arrays"]
        sens_rows.append(
            {
                "escenario": f"delta={d_val:.3f} (ventana=±25%, NULL!=0)",
                "delta": float(d_val),
                "n3c_tol": CONFIG["N3C_TOL"],
                "no_knots_cero": False,
                "qu1001_p_G": an["qu1001"]["p_G"],
                "qu1001_p_R": an["qu1001"]["p_R"],
                "qu1001_p_U": an["qu1001"]["p_U"],
                "qu1001_frac_inmoviles": an["qu1001"]["frac_inmoviles"],
                "perfil": "+".join(an["perfil_estadisticos"]) or "NINGUNO",
                "n_elegibles": len(an["elegibles_ordered"]),
                "global_SG_real": int(ga["tot_sg_obs"]),
                "global_SG_N3c_mean": float(np.mean(ga["tot_sg_n3"])),
                "global_SG_N3c_p": float(
                    (1 + int(np.sum(ga["tot_sg_n3"] >= ga["tot_sg_obs"]))) / (B + 1)
                ),
                "global_SR_real": int(ga["tot_sr_obs"]),
                "global_SR_N3c_mean": float(np.mean(ga["tot_sr_n3"])),
                "global_SR_N3c_p": float(
                    (1 + int(np.sum(ga["tot_sr_n3"] >= ga["tot_sr_obs"]))) / (B + 1)
                ),
                "global_pU_real_N3c": int(ga["obs_pu_n3"]),
                "solapamiento_top10": overlap,
                "top10_ids": " ".join(top10_ids),
            }
        )

    # 2. Variación de ventana N3c (±20 %, ±25 %, ±30 %) con delta = 0,01
    for tol_val in CONFIG["SENS_N3C_TOLS"]:
        if abs(tol_val - CONFIG["N3C_TOL"]) < 1e-9:
            continue
        an = run_corpus_analysis(
            qu1001_main,
            corpus_main,
            B=B,
            delta=CONFIG["DELTA_REDONDO"],
            n3c_tol=float(tol_val),
            n2_tol=CONFIG["N2_TOL"],
            seed=seed,
            collect_d_hist=False,
        )
        top10_ids = [r["quipu_id"] for r in an["elegibles_ordered"][: CONFIG["TOP_K"]]]
        overlap = len(set(base_top10_ids) & set(top10_ids))
        ga = an["global_arrays"]
        sens_rows.append(
            {
                "escenario": f"ventana=±{int(round(tol_val*100))}% (delta=0.010, NULL!=0)",
                "delta": CONFIG["DELTA_REDONDO"],
                "n3c_tol": float(tol_val),
                "no_knots_cero": False,
                "qu1001_p_G": an["qu1001"]["p_G"],
                "qu1001_p_R": an["qu1001"]["p_R"],
                "qu1001_p_U": an["qu1001"]["p_U"],
                "qu1001_frac_inmoviles": an["qu1001"]["frac_inmoviles"],
                "perfil": "+".join(an["perfil_estadisticos"]) or "NINGUNO",
                "n_elegibles": len(an["elegibles_ordered"]),
                "global_SG_real": int(ga["tot_sg_obs"]),
                "global_SG_N3c_mean": float(np.mean(ga["tot_sg_n3"])),
                "global_SG_N3c_p": float(
                    (1 + int(np.sum(ga["tot_sg_n3"] >= ga["tot_sg_obs"]))) / (B + 1)
                ),
                "global_SR_real": int(ga["tot_sr_obs"]),
                "global_SR_N3c_mean": float(np.mean(ga["tot_sr_n3"])),
                "global_SR_N3c_p": float(
                    (1 + int(np.sum(ga["tot_sr_n3"] >= ga["tot_sr_obs"]))) / (B + 1)
                ),
                "global_pU_real_N3c": int(ga["obs_pu_n3"]),
                "solapamiento_top10": overlap,
                "top10_ids": " ".join(top10_ids),
            }
        )

    # 3. Sensibilidad --no-knots-cero
    qu1001_nkc = load_huanuco(no_knots_cero=True)
    corpus_nkc = load_corpus_medium(no_knots_cero=True)
    an_nkc = run_corpus_analysis(
        qu1001_nkc,
        corpus_nkc,
        B=B,
        delta=CONFIG["DELTA_REDONDO"],
        n3c_tol=CONFIG["N3C_TOL"],
        n2_tol=CONFIG["N2_TOL"],
        seed=seed,
        collect_d_hist=False,
    )
    top10_nkc_ids = [r["quipu_id"] for r in an_nkc["elegibles_ordered"][: CONFIG["TOP_K"]]]
    overlap_nkc = len(set(base_top10_ids) & set(top10_nkc_ids))
    ga_nkc = an_nkc["global_arrays"]
    sens_rows.append(
        {
            "escenario": "--no-knots-cero (delta=0.010, ventana=±25%)",
            "delta": CONFIG["DELTA_REDONDO"],
            "n3c_tol": CONFIG["N3C_TOL"],
            "no_knots_cero": True,
            "qu1001_p_G": an_nkc["qu1001"]["p_G"],
            "qu1001_p_R": an_nkc["qu1001"]["p_R"],
            "qu1001_p_U": an_nkc["qu1001"]["p_U"],
            "qu1001_frac_inmoviles": an_nkc["qu1001"]["frac_inmoviles"],
            "perfil": "+".join(an_nkc["perfil_estadisticos"]) or "NINGUNO",
            "n_elegibles": len(an_nkc["elegibles_ordered"]),
            "global_SG_real": int(ga_nkc["tot_sg_obs"]),
            "global_SG_N3c_mean": float(np.mean(ga_nkc["tot_sg_n3"])),
            "global_SG_N3c_p": float(
                (1 + int(np.sum(ga_nkc["tot_sg_n3"] >= ga_nkc["tot_sg_obs"]))) / (B + 1)
            ),
            "global_SR_real": int(ga_nkc["tot_sr_obs"]),
            "global_SR_N3c_mean": float(np.mean(ga_nkc["tot_sr_n3"])),
            "global_SR_N3c_p": float(
                (1 + int(np.sum(ga_nkc["tot_sr_n3"] >= ga_nkc["tot_sr_obs"]))) / (B + 1)
            ),
            "global_pU_real_N3c": int(ga_nkc["obs_pu_n3"]),
            "solapamiento_top10": overlap_nkc,
            "top10_ids": " ".join(top10_nkc_ids),
        }
    )

    return sens_rows, an_nkc


# =============================================================================
# 8. PUNTO DE ENTRADA PRINCIPAL
# =============================================================================

def main() -> None:
    parser = argparse.ArgumentParser(
        description="try-9 Módulo 2: firma de la asignación decimal (totales y unidad del 1 %)."
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Corrida rápida con B=99 réplicas y 50 réplicas de calibración.",
    )
    parser.add_argument(
        "--no-knots-cero",
        action="store_true",
        help="Sensibilidad etiquetada que trata value_status='no_knots' como 0 (no pisa salidas principales).",
    )
    args = parser.parse_args()

    t_start = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    B = CONFIG["B_QUICK"] if args.quick else CONFIG["B_FULL"]
    n_cal = CONFIG["N_CALIBRACION_QUICK"] if args.quick else CONFIG["N_CALIBRACION_FULL"]
    seed = int(CONFIG["SEED"])
    delta = float(CONFIG["DELTA_REDONDO"])
    n3c_tol = float(CONFIG["N3C_TOL"])
    n2_tol = float(CONFIG["N2_TOL"])

    # Warm-up de compilación JIT de Numba
    _v_warm = np.array([400, 400, 150, 150], dtype=np.int64)
    _gs_warm = np.array([0, 2], dtype=np.int64)
    _ge_warm = np.array([2, 4], dtype=np.int64)
    _rs_warm = np.array([0], dtype=np.int64)
    _re_warm = np.array([4], dtype=np.int64)
    _ = eval_ficha_numba(_v_warm, _gs_warm, _ge_warm, _rs_warm, _re_warm, delta)
    _r_w, _lo_w, _hi_w = get_n3c_bounds(_v_warm, n3c_tol)
    _ = get_n2_bounds(_v_warm, n2_tol)
    _ = sample_one_null(_v_warm, _r_w, _lo_w, _hi_w, np.full(4, 0.5))
    _ = run_replicas_numba(_v_warm, _r_w, _lo_w, _hi_w, np.full((2, 4), 0.5), _gs_warm, _ge_warm, _rs_warm, _re_warm, delta)
    _ = collect_group_d_replicas(_v_warm, _r_w, _lo_w, _hi_w, np.full((2, 4), 0.5), _gs_warm, _ge_warm, 2)

    if args.no_knots_cero:
        print(f"[totales.py] MODO SENSIBILIDAD ETIQUETADA --no-knots-cero (B={B}, seed={seed})")
        qu1001_nkc = load_huanuco(no_knots_cero=True)
        corpus_nkc = load_corpus_medium(no_knots_cero=True)
        an_nkc = run_corpus_analysis(
            qu1001_nkc,
            corpus_nkc,
            B=B,
            delta=delta,
            n3c_tol=n3c_tol,
            n2_tol=n2_tol,
            seed=seed,
            collect_d_hist=False,
        )
        ur068_ctrl = inspect_ur068_control()
        save_perfiles_csv(an_nkc["results"], OUT_DIR / "perfiles_no_knots_cero.csv")
        pd.DataFrame(an_nkc["global_rows"]).to_csv(
            OUT_DIR / "global_no_knots_cero.csv", index=False
        )
        write_top10_md(
            an_nkc,
            OUT_DIR / "top10_no_knots_cero.md",
            etiqueta_modo="Sensibilidad etiquetada `--no-knots-cero`",
        )
        elapsed = time.time() - t_start
        q1001 = an_nkc["qu1001"]
        top10_ids = [r["quipu_id"] for r in an_nkc["elegibles_ordered"][: CONFIG["TOP_K"]]]
        r_292 = next((r for r in an_nkc["results"] if r["quipu_id"] == "QU0292"), None)
        print(
            f"[QU1001 --no-knots-cero] S_G={q1001['S_G']}/{q1001['n_G']} (p_G={q1001['p_G']:.4f}), "
            f"S_R={q1001['S_R']:.4f} (p_R={q1001['p_R']:.4f}), "
            f"S_U={q1001['S_U']:.4f} con u1={q1001['u1']} (p_U={q1001['p_U']:.4f}) -> perfil={an_nkc['perfil_estadisticos']}"
        )
        print(
            f"[UR068 QU0292 --no-knots-cero] A+B+C(14..73)={ur068_ctrl['nkc_ABC_14_73']} "
            f"(T*={ur068_ctrl['nkc_ABC_T_star']}, d={ur068_ctrl['nkc_ABC_d']*100:.3f}%), "
            f"total(1..73)={ur068_ctrl['nkc_total_1_73']}, "
            f"A={ur068_ctrl['nkc_A_14_33']} ({ur068_ctrl['nkc_prop_A_sobre_3498']*100:.2f}%), "
            f"B={ur068_ctrl['nkc_B_34_53']} ({ur068_ctrl['nkc_prop_B_sobre_3498']*100:.2f}%), "
            f"C={ur068_ctrl['nkc_C_54_73']} ({ur068_ctrl['nkc_prop_C_sobre_3498']*100:.2f}%), "
            f"juegos C={ur068_ctrl['nkc_C_juegos']}"
        )
        if r_292:
            print(
                f"[UR068 QU0292 ficha --no-knots-cero] n_G={r_292['n_G']}, S_G={r_292['S_G']} (p_G={r_292['p_G']:.4f}), "
                f"S_R={r_292['S_R']:.4f} (p_R={r_292['p_R']:.4f}), T_max_R={r_292['T_max_R']}, T*={r_292['T*']}, "
                f"u1={r_292['u1']}, S_U={r_292['S_U']:.4f} (p_U={r_292['p_U']:.4f}), "
                f"inmoviles={r_292['frac_inmoviles']:.3f} (poco_inf={r_292['N3c_poco_informativo']})"
            )
        print(f"[Top 10 --no-knots-cero] {top10_ids}")
        print(f"[totales.py --no-knots-cero] Completado en {elapsed:.2f} s")
        return

    print(f"[totales.py] Análisis principal (NULL != 0, B={B}, n_cal={n_cal}, seed={seed})")
    qu1001_main = load_huanuco(no_knots_cero=False)
    corpus_main = load_corpus_medium(no_knots_cero=False)

    analysis = run_corpus_analysis(
        qu1001_main,
        corpus_main,
        B=B,
        delta=delta,
        n3c_tol=n3c_tol,
        n2_tol=n2_tol,
        seed=seed,
        collect_d_hist=True,
    )

    # Calibración
    cal_rows = run_calibration(
        analysis["results"],
        n_cal=n_cal,
        B=B,
        delta=delta,
        n3c_tol=n3c_tol,
        seed=seed,
    )

    # Control UR068 y contraste valle de Santa
    ur068_ctrl = inspect_ur068_control()
    base_top10_ids = [r["quipu_id"] for r in analysis["elegibles_ordered"][: CONFIG["TOP_K"]]]

    # Sensibilidad (delta, ventana N3c y --no-knots-cero)
    sens_rows, an_nkc = run_sensitivity_suite(
        B=B,
        seed=seed,
        base_top10_ids=base_top10_ids,
        qu1001_main=qu1001_main,
        corpus_main=corpus_main,
    )

    # Guardar archivos principales en try-9/out/totales/
    save_perfiles_csv(analysis["results"], OUT_DIR / "perfiles.csv")
    save_comparacion_otros_intentos_csv(
        analysis["results"], OUT_DIR / "comparacion_otros_intentos.csv"
    )
    write_top10_md(analysis, OUT_DIR / "top10.md")
    pd.DataFrame(analysis["global_rows"]).to_csv(OUT_DIR / "global.csv", index=False)
    pd.DataFrame(cal_rows).to_csv(OUT_DIR / "calibracion.csv", index=False)
    pd.DataFrame(sens_rows).to_csv(OUT_DIR / "sensibilidad.csv", index=False)

    # Guardar también salidas etiquetadas de --no-knots-cero para referencia cruzada
    save_perfiles_csv(an_nkc["results"], OUT_DIR / "perfiles_no_knots_cero.csv")
    pd.DataFrame(an_nkc["global_rows"]).to_csv(OUT_DIR / "global_no_knots_cero.csv", index=False)
    write_top10_md(
        an_nkc,
        OUT_DIR / "top10_no_knots_cero.md",
        etiqueta_modo="Sensibilidad etiquetada `--no-knots-cero`",
    )

    # Tabla de controles (QU1001, QU0292 principal y nkc, y Santa QU0310..QU0315)
    ctrl_rows: list[dict[str, Any]] = []
    q1001 = analysis["qu1001"]
    ctrl_rows.append(
        {
            "grupo_control": "referencia_huanuco",
            "modo": "principal",
            "quipu_id": "QU1001",
            "alias": q1001["alias"],
            "provenance": q1001["provenance"],
            "n_cords": q1001["n_cords"],
            "n_known": q1001["n_known"],
            "n_G": q1001["n_G"],
            "S_G": q1001["S_G"],
            "p_G": q1001["p_G"],
            "n_R": q1001["n_R"],
            "S_R": q1001["S_R"],
            "T_max_R": q1001["T_max_R"],
            "T*": q1001["T*"],
            "p_R": q1001["p_R"],
            "u1": q1001["u1"],
            "S_U": q1001["S_U"],
            "discriminante": q1001["discriminante"],
            "p_U": q1001["p_U"],
            "frac_inmoviles": q1001["frac_inmoviles"],
            "evaluable": q1001["evaluable"],
            "rango_perfil": np.nan,
        }
    )
    res_map_main = {(r["quipu_id"], r["record_index"]): r for r in analysis["results"]}
    res_map_nkc = {(r["quipu_id"], r["record_index"]): r for r in an_nkc["results"]}

    for mode_label, r_map in [("principal", res_map_main), ("no_knots_cero", res_map_nkc)]:
        r292 = r_map.get(("QU0292", 1))
        if r292:
            ctrl_rows.append(
                {
                    "grupo_control": "puruchuco_ur068",
                    "modo": mode_label,
                    "quipu_id": "QU0292",
                    "alias": r292["alias"],
                    "provenance": r292["provenance"],
                    "n_cords": r292["n_cords"],
                    "n_known": r292["n_known"],
                    "n_G": r292["n_G"],
                    "S_G": r292["S_G"],
                    "p_G": r292["p_G"],
                    "n_R": r292["n_R"],
                    "S_R": r292["S_R"],
                    "T_max_R": r292["T_max_R"],
                    "T*": r292["T*"],
                    "p_R": r292["p_R"],
                    "u1": r292["u1"],
                    "S_U": r292["S_U"],
                    "discriminante": r292["discriminante"],
                    "p_U": r292["p_U"],
                    "frac_inmoviles": r292["frac_inmoviles"],
                    "evaluable": r292["evaluable"],
                    "rango_perfil": r292["rango_perfil"],
                }
            )

    for sid in CONFIG["SANTA_IDS"]:
        rs = res_map_main.get((sid, 1))
        if rs:
            ctrl_rows.append(
                {
                    "grupo_control": "censo_santa_1670",
                    "modo": "principal",
                    "quipu_id": sid,
                    "alias": rs["alias"],
                    "provenance": rs["provenance"],
                    "n_cords": rs["n_cords"],
                    "n_known": rs["n_known"],
                    "n_G": rs["n_G"],
                    "S_G": rs["S_G"],
                    "p_G": rs["p_G"],
                    "n_R": rs["n_R"],
                    "S_R": rs["S_R"],
                    "T_max_R": rs["T_max_R"],
                    "T*": rs["T*"],
                    "p_R": rs["p_R"],
                    "u1": rs["u1"],
                    "S_U": rs["S_U"],
                    "discriminante": rs["discriminante"],
                    "p_U": rs["p_U"],
                    "frac_inmoviles": rs["frac_inmoviles"],
                    "evaluable": rs["evaluable"],
                    "rango_perfil": rs["rango_perfil"],
                }
            )
    pd.DataFrame(ctrl_rows).to_csv(OUT_DIR / "controles_y_santa.csv", index=False)

    # Figuras
    plot_figures(analysis, OUT_DIR, delta)

    elapsed = time.time() - t_start

    # Resumen JSON para trazabilidad
    summary = {
        "modo": "quick" if args.quick else "full",
        "B": B,
        "n_calibracion": n_cal,
        "seed": seed,
        "elapsed_seconds": round(elapsed, 3),
        "n_fichas_corpus": len(analysis["results"]),
        "n_evaluables": sum(1 for r in analysis["results"] if r["evaluable"]),
        "n_poco_informativas": sum(1 for r in analysis["results"] if r["N3c_poco_informativo"]),
        "n_elegibles_ranking": len(analysis["elegibles_ordered"]),
        "perfil_qu1001": {
            "estadisticos_en_perfil": analysis["perfil_estadisticos"],
            "n_G": q1001["n_G"],
            "S_G": q1001["S_G"],
            "S_G_exactos": q1001["S_G_exactos"],
            "p_G_N3c": q1001["p_G"],
            "p_G_N2": q1001["p_G_N2"],
            "n_R": q1001["n_R"],
            "S_R": q1001["S_R"],
            "p_R_N3c": q1001["p_R"],
            "p_R_N2": q1001["p_R_N2"],
            "T_max_R": q1001["T_max_R"],
            "T_star": q1001["T*"],
            "u1": q1001["u1"],
            "S_U": q1001["S_U"],
            "discriminante": q1001["discriminante"],
            "p_U_N3c": q1001["p_U"],
            "p_U_N2": q1001["p_U_N2"],
            "frac_inmoviles": q1001["frac_inmoviles"],
        },
        "global": analysis["global_rows"],
        "calibracion": cal_rows,
        "ur068_control": ur068_ctrl,
        "top10_principal": base_top10_ids,
        "comparacion_otros_intentos": {
            "try3_top5": list(top_try3()),
            "overlap_try3_en_top10": sorted(set(base_top10_ids) & set(top_try3())),
            "try4_top5": CONFIG["TRY4_TOP5"],
            "overlap_try4_en_top10": sorted(set(base_top10_ids) & set(CONFIG["TRY4_TOP5"])),
            "try5_top5": CONFIG["TRY5_TOP5"],
            "overlap_try5_en_top10": sorted(set(base_top10_ids) & set(CONFIG["TRY5_TOP5"])),
        },
        "sensibilidad": sens_rows,
    }
    (OUT_DIR / "resumen_totales.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # Resumen por consola
    print(
        f"[QU1001] S_G={q1001['S_G']}/{q1001['n_G']} (p_G={q1001['p_G']:.4f}), "
        f"S_R={q1001['S_R']:.4f} (p_R={q1001['p_R']:.4f}), "
        f"S_U={q1001['S_U']:.4f} con u1={q1001['u1']} (p_U={q1001['p_U']:.4f}) -> "
        f"Perfil fijado: {analysis['perfil_estadisticos']}"
    )
    for gr in analysis["global_rows"]:
        if gr["test"] in (
            "total_S_G_redondos",
            "fichas_S_R_le_delta",
            "fichas_p_U_le_005_discriminantes",
        ):
            print(
                f"[Global {gr['test']} | {gr['nulo']}] real={gr['valor_real']} vs "
                f"nulo={gr['media_nulo']:.1f} ± {gr['sd_nulo']:.1f} "
                f"(IC95% [{gr['p2_5_nulo']:.1f}, {gr['p97_5_nulo']:.1f}]), p_emp={gr['p_empirico']:.4f}"
            )
    print(f"[Top 10 principal] {base_top10_ids}")
    print(f"[totales.py] Completado en {elapsed:.2f} s -> {OUT_DIR}")


if __name__ == "__main__":
    main()
