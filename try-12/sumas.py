"""try-12 · Sumas de Ascher con el Khipu Field Guide como control externo (enfoque final 2).

Ejecución desde la raíz:
  .venv/bin/python try-12/sumas.py [--quick]

Implementa:
  1. Cruce del corpus con el Khipu Field Guide (KFG, Ashok Khosla, `kfg.py`).
  2. Detector de sumas colgante-colgante según criterios del KFG (`ascher_sums_overview.html`),
     con reglas R0 (NULL != 0), R2 (cero verificado, principal) y R3 (estricta: B o R -> NULL),
     y sensibilidad con >= 3 sumandos positivos.
  3. Validación externa contra las 6.956 sumas PP y el Ascher Sum Browser del KFG.
  4. Tests contra tres nulos dentro de cada ficha (B = 199, 19 en --quick, semilla 2026):
     - N_orden_mayor: permutar el orden de los grupos completos (M6).
     - N1g: permutar valores conocidos dentro de cada grupo (orden menor).
     - N1v: permutar valores conocidos en toda la ficha.
  5. Evaluación de controles positivos, ensayo de potencia en 100 fichas anfitrionas,
     cruce con las zonas de 6 unidades (`try-5-m/comun.py`) y auditoría de candidatos.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import math
import os
import sqlite3
import sys
import time
from collections import Counter
from contextlib import closing
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib-try12")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from numba import njit
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
DATA = REPO / "data"
OUT = ROOT / "out"

sys.path.insert(0, str(ROOT))
import kfg as kfg_mod

# Importar try-5-m/comun.py sin modificarlo
_spec_comun = importlib.util.spec_from_file_location("comun", REPO / "try-5-m" / "comun.py")
comun = importlib.util.module_from_spec(_spec_comun)
_spec_comun.loader.exec_module(comun)

SEED = 2026
CONTROLES = {
    "QU0287", "QU0297", "QU0288", "QU0292", "QU0290", "QU0291",
    "QU0131", "QU0067", "QU0048", "QU0001",
}
FAMILIAS_DUP = {
    "QU0118": "QU0118↔QU0458",
    "QU0458": "QU0118↔QU0458",
    "QU0269": "QU0269↔QU0434",
    "QU0434": "QU0269↔QU0434",
}
# En los tests globales cada familia cuenta una sola vez (menor quipu_id)
EXCLUIDOS_DUP_GLOBAL = {"QU0458", "QU0434"}


# =============================================================== 1. Detector JIT y detallado
@njit
def detectar_conteos_jit(vals: np.ndarray, min_pos: int = 2, max_win: int = 250) -> tuple[int, int, int]:
    """Detector rápido en Numba para los nulos.
    vals: int64 array donde -1 representa NULL.
    Por cada cuerda con valor >= 11 busca a su derecha (handedness > 0) y a su izquierda
    (handedness < 0) si existe al menos un tramo contiguo de sumandos en ventana <= max_win
    sin NULL intermedios, saltando ceros, con >= min_pos sumandos > 0 cuya suma exacta sea v.
    """
    n = len(vals)
    n_sumas = 0
    n_der = 0
    n_izq = 0
    for i in range(n):
        v = vals[i]
        if v < 11:
            continue
        # Derecha: sumandos a la derecha del total (j > i) -> total a la izquierda de los sumandos
        found_r = False
        lim_r = n if i + 1 + max_win > n else i + 1 + max_win
        for a in range(i + 1, lim_r):
            va = vals[a]
            if va <= 0 or va >= v:
                continue
            s = va
            npos = 1
            for b in range(a + 1, lim_r):
                vb = vals[b]
                if vb < 0:
                    break
                if vb == 0:
                    continue
                s += vb
                npos += 1
                if s >= v:
                    if s == v and npos >= min_pos:
                        found_r = True
                    break
            if found_r:
                break
        if found_r:
            n_sumas += 1
            n_der += 1

        # Izquierda: sumandos a la izquierda del total (j < i) -> total a la derecha de los sumandos
        found_l = False
        lim_l = -1 if i - 1 - max_win < -1 else i - 1 - max_win
        for b in range(i - 1, lim_l, -1):
            vb = vals[b]
            if vb <= 0 or vb >= v:
                continue
            s = vb
            npos = 1
            for a in range(b - 1, lim_l, -1):
                va = vals[a]
                if va < 0:
                    break
                if va == 0:
                    continue
                s += va
                npos += 1
                if s >= v:
                    if s == v and npos >= min_pos:
                        found_l = True
                    break
            if found_l:
                break
        if found_l:
            n_sumas += 1
            n_izq += 1
    return n_sumas, n_der, n_izq


def detectar_sumas_detalle(vals: np.ndarray, min_pos: int = 2, max_win: int = 250) -> list[dict]:
    """Detector detallado con navaja de Occam (menor número de sumandos > 0, luego tramo más corto
    y más cercano al total) en cada dirección (derecha e izquierda), como el KFG."""
    n = len(vals)
    out = []
    for i in range(n):
        v = int(vals[i])
        if v < 11:
            continue
        # Derecha (sumandos a la derecha del total: a > i, handedness > 0)
        best_r = None
        lim_r = min(n, i + 1 + max_win)
        for a in range(i + 1, lim_r):
            va = int(vals[a])
            if va <= 0 or va >= v:
                continue
            s = va
            pos_idx = [a]
            for b in range(a + 1, lim_r):
                vb = int(vals[b])
                if vb < 0:
                    break
                if vb == 0:
                    continue
                s += vb
                pos_idx.append(b)
                if s >= v:
                    if s == v and len(pos_idx) >= min_pos:
                        cand = (len(pos_idx), b - a + 1, a - i, a, b, pos_idx)
                        if best_r is None or cand[:5] < best_r[:5]:
                            best_r = cand
                    break
        if best_r is not None:
            npos, span_len, dist, a, b, pos_idx = best_r
            out.append({
                "total_idx": i,
                "total_val": v,
                "num_pos_summands": npos,
                "num_span_cords": span_len,
                "handedness_dir": "derecha",
                "handedness": dist,
                "start_idx": a,
                "end_idx": b,
                "pos_indices": pos_idx,
                "pos_values": tuple(int(vals[k]) for k in pos_idx),
            })

        # Izquierda (sumandos a la izquierda del total: b < i, handedness < 0)
        best_l = None
        lim_l = max(-1, i - 1 - max_win)
        for b in range(i - 1, lim_l, -1):
            vb = int(vals[b])
            if vb <= 0 or vb >= v:
                continue
            s = vb
            pos_idx = [b]
            for a in range(b - 1, lim_l, -1):
                va = int(vals[a])
                if va < 0:
                    break
                if va == 0:
                    continue
                s += va
                pos_idx.append(a)
                if s >= v:
                    if s == v and len(pos_idx) >= min_pos:
                        cand = (len(pos_idx), b - a + 1, i - b, a, b, list(reversed(pos_idx)))
                        if best_l is None or cand[:5] < best_l[:5]:
                            best_l = cand
                    break
        if best_l is not None:
            npos, span_len, dist, a, b, pos_idx = best_l
            out.append({
                "total_idx": i,
                "total_val": v,
                "num_pos_summands": npos,
                "num_span_cords": span_len,
                "handedness_dir": "izquierda",
                "handedness": -dist,
                "start_idx": a,
                "end_idx": b,
                "pos_indices": pos_idx,
                "pos_values": tuple(int(vals[k]) for k in pos_idx),
            })
    return out


# =============================================================== 2. Carga del corpus con R0, R2, R3
SQL_LARGE = """
SELECT c.quipu_id, c.record_index, c.recorded_order, c.cord_id,
       c.total_value, c.value_status, c.color_pattern,
       c.okr_group_id, c.group_spacing_cm, c.okr_classification,
       o.TERMINATION
FROM cord AS c
LEFT JOIN okr_cord AS o ON c.cord_id LIKE 'okr:%'
    AND o.CORD_ID = CAST(substr(c.cord_id, instr(c.cord_id, 'cord:') + 5) AS INT)
WHERE c.okr_level = 1 AND c.quipu_id != 'QU1001'
ORDER BY c.quipu_id, c.record_index, c.recorded_order, c.cord_id
"""


def cargar_fichas_reglas(db_path: Path = DATA / "large" / "quipus.sqlite") -> list[dict]:
    """Carga las 587 fichas de nivel 1 con vectores de valores bajo R0, R2 y R3,
    además de metadatos de rotura y hueco medido."""
    filas: dict[tuple[str, int], list] = {}
    with closing(sqlite3.connect(f"{db_path.as_uri()}?mode=ro", uri=True)) as con:
        meta_q = {
            r[0]: (r[1] or "", r[2] or "", r[3] or "")
            for r in con.execute("SELECT quipu_id, alias, provenance, museum FROM quipu").fetchall()
        }
        clusters_q: dict[str, dict[int, tuple]] = {}
        for q, cid, s_pos, e_pos, sp in con.execute(
            "SELECT quipu_id, CLUSTER_ID, START_POSITION, END_POSITION, SPACING FROM okr_cord_cluster"
        ):
            clusters_q.setdefault(q, {})[cid] = (s_pos, e_pos, sp)

        for r in con.execute(SQL_LARGE):
            filas.setdefault((r[0], r[1]), []).append(r)

    fichas = []
    for (q, ri), rows in filas.items():
        n = len(rows)
        v_r0 = np.full(n, -1, dtype=np.int64)
        v_r2 = np.full(n, -1, dtype=np.int64)
        v_r3 = np.full(n, -1, dtype=np.int64)
        orden = []
        cord_ids = []
        colores = []
        gids = []
        terms = []

        n_con_term = 0
        n_rotas_b = 0

        for idx, r in enumerate(rows):
            _, _, rec_ord, cid, tot_val, v_status, col, gid, sp_cm, clf, term = r
            orden.append(rec_ord)
            cord_ids.append(cid)
            colores.append(col or "")
            gids.append(-1 if gid is None else int(gid))
            t_str = (term or "").strip()
            terms.append(t_str)
            if t_str:
                n_con_term += 1
                if t_str == "B":
                    n_rotas_b += 1

            # R0: NULL != 0 (solo available con total_value no nulo)
            val0 = int(tot_val) if tot_val is not None else -1
            v_r0[idx] = val0

            # R2: cero verificado (no_knots con terminación K, U o D -> 0)
            if tot_val is not None:
                val2 = int(tot_val)
            elif v_status == "no_knots" and t_str in ("K", "U", "D"):
                val2 = 0
            else:
                val2 = -1
            v_r2[idx] = val2

            # R3: estricta = R2 con toda cuerda de terminación B o R -> NULL
            if t_str in ("B", "R"):
                val3 = -1
            else:
                val3 = val2
            v_r3[idx] = val3

        b = comun.grupos(gids)
        sp = np.array([np.nan if rows[a][8] is None else float(rows[a][8]) for a, _ in b], dtype=float)

        # Grupos por lista de índices para mapeo [grupo, posición] del KFG
        g_list = []
        cur_gid = object()
        for idx, r in enumerate(rows):
            gid = r[7]
            if gid != cur_gid or gid is None:
                g_list.append([])
                cur_gid = gid
            g_list[-1].append(idx)

        # Hueco medido en okr_cord_cluster: START_POSITION(g+1) - END_POSITION(g)
        cl_map = clusters_q.get(q, {})
        uniq_gids = [rows[a][7] for a, _ in b if rows[a][7] is not None]
        tiene_hueco_medido = False
        huecos_medidos = []
        for ga, gb in zip(uniq_gids[:-1], uniq_gids[1:]):
            if ga in cl_map and gb in cl_map:
                sa, ea, _ = cl_map[ga]
                sb, eb, _ = cl_map[gb]
                if ea is not None and sb is not None and (sb > 0 or ea > 0):
                    tiene_hueco_medido = True
                    huecos_medidos.append(float(sb) - float(ea))

        alias, prov, museum = meta_q.get(q, ("", "", ""))
        reg = comun.region(prov)

        # Estructura compatible con comun.zonas(f) (usando R2 para v)
        v_float_r2 = np.where(v_r2 >= 0, v_r2.astype(float), np.nan)
        fichas.append({
            "quipu_id": q,
            "record_index": ri,
            "alias": alias,
            "provenance": prov,
            "museum": museum,
            "region": reg,
            "n_cuerdas": n,
            "orden": orden,
            "cord_ids": cord_ids,
            "c": colores,
            "b": b,
            "sp": sp,
            "v": v_float_r2,
            "vals": {"R0": v_r0, "R2": v_r2, "R3": v_r3},
            "g_list": g_list,
            "n_con_term": n_con_term,
            "n_rotas_b": n_rotas_b,
            "frac_rotas": (n_rotas_b / n_con_term) if n_con_term > 0 else np.nan,
            "tiene_hueco_medido": int(tiene_hueco_medido),
            "familia_dup": FAMILIAS_DUP.get(q, ""),
            "es_control": int(q in CONTROLES),
        })
    return fichas


# =============================================================== 3. Nulos dentro de la ficha
def perm_orden_mayor(vals: np.ndarray, b: list[tuple[int, int]], rng: np.random.Generator) -> np.ndarray:
    """N-orden-mayor (M6): permuta el orden de los grupos completos (cada grupo conserva sus cuerdas),
    pero las posiciones NULL quedan fijas."""
    n = len(vals)
    m = len(b)
    if m <= 1:
        return vals.copy()
    perm = rng.permutation(m)
    # Secuencia de valores conocidos si reordenamos los grupos enteros
    known_reordered = []
    for g_idx in perm:
        s, e = b[g_idx]
        for k in range(s, e):
            if vals[k] >= 0:
                known_reordered.append(vals[k])
    out = vals.copy()
    ptr = 0
    for i in range(n):
        if out[i] >= 0:
            out[i] = known_reordered[ptr]
            ptr += 1
    return out


def perm_n1g(vals: np.ndarray, b: list[tuple[int, int]], rng: np.random.Generator) -> np.ndarray:
    """N1g (orden menor): permuta los valores conocidos dentro de cada grupo; posiciones NULL fijas."""
    out = vals.copy()
    for s, e in b:
        pos = [k for k in range(s, e) if out[k] >= 0]
        if len(pos) > 1:
            sub = np.array([out[k] for k in pos], dtype=np.int64)
            rng.shuffle(sub)
            for idx_p, k in enumerate(pos):
                out[k] = sub[idx_p]
    return out


def perm_n1v(vals: np.ndarray, pos_known: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """N1v: permuta los valores conocidos en toda la ficha; posiciones NULL fijas."""
    out = vals.copy()
    if len(pos_known) > 1:
        sub = out[pos_known].copy()
        rng.shuffle(sub)
        out[pos_known] = sub
    return out


# =============================================================== 4. Validación externa contra el KFG
def ejecutar_validacion_externa(
    fichas: list[dict],
    ficha_to_kfg: dict[tuple[str, int], dict],
    pps_rows: list[dict],
) -> tuple[list[dict], list[dict]]:
    """Compara nuestro detector (R0, R2, R3 y sensibilidad >=3 sumandos) con el KFG."""
    kfg_by_ficha: dict[tuple[str, int], list[dict]] = {}
    kfg_to_fk = {v["kfg_id"]: k for k, v in ficha_to_kfg.items()}
    for r in pps_rows:
        fk = kfg_to_fk.get(r["name"])
        if fk is not None:
            kfg_by_ficha.setdefault(fk, []).append(r)

    val_por_ficha = []
    resumen_rows = []

    for regla in ("R0", "R2", "R3"):
        our_counts_browser = []
        kfg_counts_browser = []
        tot_kfg_sums = 0
        tot_our_sums = 0
        tot_our_sums_min3 = 0
        tot_rec_gp = 0
        tot_rec_fb = 0
        tot_map_fail = 0

        for f in fichas:
            fk = (f["quipu_id"], f["record_index"])
            kinfo = ficha_to_kfg.get(fk)
            vals = f["vals"][regla]
            ours = detectar_sumas_detalle(vals, min_pos=2, max_win=250)
            n_ours_min3, _, _ = detectar_conteos_jit(vals, 3, 250)
            tot_our_sums += len(ours)
            tot_our_sums_min3 += int(n_ours_min3)

            en_browser = bool(kinfo and kinfo["en_kfg_browser"])
            kfg_pp_browser = int(kinfo["kfg_pp"]) if en_browser else -1
            if en_browser:
                our_counts_browser.append(len(ours))
                kfg_counts_browser.append(kfg_pp_browser)

            krows = kfg_by_ficha.get(fk, [])
            tot_kfg_sums += len(krows)

            our_cord_totals = {(s["total_idx"], s["total_val"]) for s in ours}
            our_val_summands = (
                {(s["total_val"], s["pos_values"]) for s in ours}
                | {(s["total_val"], tuple(reversed(s["pos_values"]))) for s in ours}
            )

            rec_gp = 0
            rec_fb = 0
            map_fail = 0
            g_list = f["g_list"]

            for kr in krows:
                g_idx = kr["group_index"]
                p_idx = kr["pos_index"]
                kval = kr["sum_cord_value"]
                mapped_idx = None
                if 0 <= g_idx < len(g_list) and 0 <= p_idx < len(g_list[g_idx]):
                    cand_idx = g_list[g_idx][p_idx]
                    # Verificamos si el valor de la cuerda en R0 o R2 coincide con kval
                    if f["vals"]["R2"][cand_idx] == kval or f["vals"]["R0"][cand_idx] == kval:
                        mapped_idx = cand_idx
                if mapped_idx is not None:
                    if (mapped_idx, kval) in our_cord_totals:
                        rec_gp += 1
                else:
                    map_fail += 1
                    if (kval, kr["pos_summand_values"]) in our_val_summands:
                        rec_fb += 1

            tot_rec_gp += rec_gp
            tot_rec_fb += rec_fb
            tot_map_fail += map_fail

            if regla == "R2":
                ours_r0 = detectar_sumas_detalle(f["vals"]["R0"], min_pos=2, max_win=250)
                val_por_ficha.append({
                    "quipu_id": f["quipu_id"],
                    "record_index": f["record_index"],
                    "kfg_id": kinfo["kfg_id"] if kinfo else "",
                    "en_kfg_browser": int(en_browser),
                    "kfg_n_sumas_browser": kfg_pp_browser if en_browser else "",
                    "kfg_n_sumas_db": len(krows),
                    "n_sumas_R0": len(ours_r0),
                    "n_sumas_R2": len(ours),
                    "n_sumas_R2_min3": int(n_ours_min3),
                    "recuperadas_gp_R2": rec_gp,
                    "recuperadas_fallback_R2": rec_fb,
                    "recuperadas_total_R2": rec_gp + rec_fb,
                    "fallos_mapeo": map_fail,
                    "recall_ficha_R2": round((rec_gp + rec_fb) / len(krows), 4) if krows else "",
                    "precision_ficha_R2": round(min(1.0, (rec_gp + rec_fb) / len(ours)), 4) if ours and krows else "",
                })

        rho, p_rho = spearmanr(our_counts_browser, kfg_counts_browser)
        pos_mask = [k > 0 or o > 0 for k, o in zip(kfg_counts_browser, our_counts_browser)]
        rho_pos, p_rho_pos = spearmanr(
            [o for o, m in zip(our_counts_browser, pos_mask) if m],
            [k for k, m in zip(kfg_counts_browser, pos_mask) if m],
        )
        exact_cnt = sum(1 for o, k in zip(our_counts_browser, kfg_counts_browser) if o == k)
        rec_tot = tot_rec_gp + tot_rec_fb
        resumen_rows.append({
            "regla": regla,
            "n_fichas_cruzadas_browser": len(our_counts_browser),
            "spearman_r": round(float(rho), 4),
            "spearman_p": float(p_rho),
            "spearman_pos_r": round(float(rho_pos), 4),
            "spearman_pos_p": float(p_rho_pos),
            "fichas_conteo_exacto": exact_cnt,
            "kfg_sumas_en_corpus": tot_kfg_sums,
            "nuestras_sumas_min2": tot_our_sums,
            "nuestras_sumas_min3": tot_our_sums_min3,
            "recuperadas_mapeo_gp": tot_rec_gp,
            "recuperadas_fallback_valores": tot_rec_fb,
            "recuperadas_total": rec_tot,
            "fallos_mapeo_gp": tot_map_fail,
            "recall_global": round(rec_tot / tot_kfg_sums, 4) if tot_kfg_sums else 0.0,
            "recall_sobre_mapeadas": round(tot_rec_gp / (tot_kfg_sums - tot_map_fail), 4)
            if (tot_kfg_sums - tot_map_fail) > 0 else 0.0,
            "precision_global": round(rec_tot / tot_our_sums, 4) if tot_our_sums else 0.0,
        })

    return val_por_ficha, resumen_rows


# =============================================================== 5. Simulaciones nulas y tests globales
def correr_nulos_y_global(
    fichas: list[dict],
    B: int = 199,
    seed: int = SEED,
) -> tuple[list[dict], list[dict], dict]:
    """Corre los 3 nulos (N_orden_mayor, N1g, N1v) para cada regla (R0, R2, R3)."""
    n_fichas = len(fichas)
    nulos_nombres = ("N_orden_mayor", "N1g", "N1v")
    reglas = ("R0", "R2", "R3")

    fichas_rows = []
    global_rows = []
    dist_plot_data = {}

    for r_idx, regla in enumerate(reglas):
        # Matrices (n_fichas, B) para n_sumas, n_der, n_izq de cada nulo
        null_sums = {nm: np.zeros((n_fichas, B), dtype=np.int64) for nm in nulos_nombres}
        null_der = {nm: np.zeros((n_fichas, B), dtype=np.int64) for nm in nulos_nombres}
        obs_sums = np.zeros(n_fichas, dtype=np.int64)
        obs_der = np.zeros(n_fichas, dtype=np.int64)
        obs_izq = np.zeros(n_fichas, dtype=np.int64)
        obs_pos_rel_grandes = np.full(n_fichas, np.nan, dtype=float)
        p_vals = {nm: np.ones(n_fichas, dtype=float) for nm in nulos_nombres}

        for i, f in enumerate(fichas):
            vals = f["vals"][regla]
            b = f["b"]
            pos_known = np.where(vals >= 0)[0]

            ns, nd, ni = detectar_conteos_jit(vals, 2, 250)
            obs_sums[i] = ns
            obs_der[i] = nd
            obs_izq[i] = ni

            # Posición relativa media de las sumas grandes ( cuartil superior de totales o >= mediana )
            if ns > 0 and f["n_cuerdas"] > 1:
                det = detectar_sumas_detalle(vals, 2, 250)
                t_vals = [d["total_val"] for d in det]
                umbral = np.median(t_vals)
                pos_grandes = [d["total_idx"] / (f["n_cuerdas"] - 1) for d in det if d["total_val"] >= umbral]
                obs_pos_rel_grandes[i] = float(np.mean(pos_grandes)) if pos_grandes else np.nan

            # Semilla determinista por (regla, ficha)
            rng_om = np.random.default_rng(seed + r_idx * 100000 + i * 10 + 1)
            rng_1g = np.random.default_rng(seed + r_idx * 100000 + i * 10 + 2)
            rng_1v = np.random.default_rng(seed + r_idx * 100000 + i * 10 + 3)

            for rep in range(B):
                v_om = perm_orden_mayor(vals, b, rng_om)
                s_om, d_om, _ = detectar_conteos_jit(v_om, 2, 250)
                null_sums["N_orden_mayor"][i, rep] = s_om
                null_der["N_orden_mayor"][i, rep] = d_om

                v_1g = perm_n1g(vals, b, rng_1g)
                s_1g, d_1g, _ = detectar_conteos_jit(v_1g, 2, 250)
                null_sums["N1g"][i, rep] = s_1g
                null_der["N1g"][i, rep] = d_1g

                v_1v = perm_n1v(vals, pos_known, rng_1v)
                s_1v, d_1v, _ = detectar_conteos_jit(v_1v, 2, 250)
                null_sums["N1v"][i, rep] = s_1v
                null_der["N1v"][i, rep] = d_1v

            for nm in nulos_nombres:
                # Cola superior para n_sumas; si n_sumas == 0 y el nulo siempre es >= 0, p = 1.0
                ge = int(np.sum(null_sums[nm][i, :] >= ns))
                p_vals[nm][i] = (1 + ge) / (1 + B)

        # BH entre todas las fichas (o sin duplicados secundarios)
        q_vals = {nm: comun.bh(p_vals[nm]) for nm in nulos_nombres}

        for i, f in enumerate(fichas):
            ns = int(obs_sums[i])
            nd = int(obs_der[i])
            ni = int(obs_izq[i])
            f_der = (nd / ns) if ns > 0 else np.nan
            fichas_rows.append({
                "quipu_id": f["quipu_id"],
                "record_index": f["record_index"],
                "regla": regla,
                "region": f["region"],
                "n_cuerdas": f["n_cuerdas"],
                "n_grupos": len(f["b"]),
                "n_conocidas": int(np.sum(f["vals"][regla] >= 0)),
                "n_ceros": int(np.sum(f["vals"][regla] == 0)),
                "n_sumas": ns,
                "n_derecha": nd,
                "n_izquierda": ni,
                "f_der": round(float(f_der), 4) if not np.isnan(f_der) else "",
                "pos_rel_sumas_grandes": round(float(obs_pos_rel_grandes[i]), 4)
                if not np.isnan(obs_pos_rel_grandes[i]) else "",
                "media_N_orden_mayor": round(float(np.mean(null_sums["N_orden_mayor"][i, :])), 3),
                "p_N_orden_mayor": round(float(p_vals["N_orden_mayor"][i]), 5),
                "q_N_orden_mayor": round(float(q_vals["N_orden_mayor"][i]), 5),
                "media_N1g": round(float(np.mean(null_sums["N1g"][i, :])), 3),
                "p_N1g": round(float(p_vals["N1g"][i]), 5),
                "q_N1g": round(float(q_vals["N1g"][i]), 5),
                "media_N1v": round(float(np.mean(null_sums["N1v"][i, :])), 3),
                "p_N1v": round(float(p_vals["N1v"][i]), 5),
                "q_N1v": round(float(q_vals["N1v"][i]), 5),
                "es_control": f["es_control"],
                "familia_dup": f["familia_dup"],
            })

        # Agregación global y por región (con duplicados contados una sola vez: excluyendo QU0458 y QU0434)
        regiones_unicas = ["TODAS"] + sorted({f["region"] for f in fichas})
        for reg_filtro in regiones_unicas:
            mask = np.array([
                (f["quipu_id"] not in EXCLUIDOS_DUP_GLOBAL)
                and (reg_filtro == "TODAS" or f["region"] == reg_filtro)
                for f in fichas
            ], dtype=bool)
            n_eval = int(np.sum(mask))
            if n_eval == 0:
                continue

            real_total = int(np.sum(obs_sums[mask]))
            real_der = int(np.sum(obs_der[mask]))
            real_f_der = (real_der / real_total) if real_total > 0 else np.nan

            for nm in nulos_nombres:
                rep_totals = np.sum(null_sums[nm][mask, :], axis=0)
                rep_der = np.sum(null_der[nm][mask, :], axis=0)
                rep_f_der = np.where(rep_totals > 0, rep_der / rep_totals, np.nan)

                mu_null = float(np.mean(rep_totals))
                sd_null = float(np.std(rep_totals, ddof=1)) if B > 1 else 0.0
                z_score = ((real_total - mu_null) / sd_null) if sd_null > 0 else 0.0
                p_global = float((1 + np.sum(rep_totals >= real_total)) / (1 + B))

                n_p05 = int(np.sum(p_vals[nm][mask] <= 0.05))
                esp_p05 = round(0.05 * n_eval, 2)
                n_q10 = int(np.sum(comun.bh(p_vals[nm][mask]) <= 0.10))

                mu_f_der = float(np.nanmean(rep_f_der))
                sd_f_der = float(np.nanstd(rep_f_der, ddof=1)) if B > 1 else 0.0
                p_f_der = float((1 + np.sum(rep_f_der >= real_f_der)) / (1 + B)) if not np.isnan(real_f_der) else np.nan

                global_rows.append({
                    "regla": regla,
                    "region": reg_filtro,
                    "nulo": nm,
                    "n_fichas_sin_dup": n_eval,
                    "sumas_reales": real_total,
                    "sumas_nulo_media": round(mu_null, 2),
                    "sumas_nulo_sd": round(sd_null, 2),
                    "sumas_destruidas": round(real_total - mu_null, 2),
                    "pct_destruido": round(100.0 * (real_total - mu_null) / real_total, 2) if real_total > 0 else 0.0,
                    "z_global": round(z_score, 3),
                    "p_global": round(p_global, 5),
                    "fichas_p05_obs": n_p05,
                    "fichas_p05_esp": esp_p05,
                    "fichas_q10_obs": n_q10,
                    "f_der_real": round(float(real_f_der), 4) if not np.isnan(real_f_der) else "",
                    "f_der_nulo_media": round(mu_f_der, 4) if not np.isnan(mu_f_der) else "",
                    "f_der_nulo_sd": round(sd_f_der, 4) if not np.isnan(sd_f_der) else "",
                    "p_f_der": round(p_f_der, 5) if not np.isnan(p_f_der) else "",
                })

                if reg_filtro == "TODAS":
                    dist_plot_data[(regla, nm)] = {
                        "real_total": real_total,
                        "rep_totals": rep_totals,
                        "real_f_der": real_f_der,
                        "rep_f_der": rep_f_der,
                    }

    return fichas_rows, global_rows, dist_plot_data


# =============================================================== 6. Controles, Potencia, Formato y Auditoría
def tabla_controles(
    fichas: list[dict],
    fichas_rows: list[dict],
    ficha_to_kfg: dict[tuple[str, int], dict],
) -> list[dict]:
    """Construye out/controles.csv con los 10 controles marcados en la SPEC."""
    by_key = {(r["quipu_id"], r["record_index"], r["regla"]): r for r in fichas_rows}
    notas_ctrl = {
        "QU0131": "Control intra-ficha Urton 2025 (G1=G2+G3+G4; KFG registra 7 sumas indexed y 5 colored)",
        "QU0001": "Ejemplo guía oficial (regla de Locke T #7 = 101 = suma cuerdas 1-6; KFG registra 1 top cord y 1 colored)",
        "QU0287": "Puruchuco Nivel I (UR063, 6 columnas; KFG registra 7 sumas PP y 5 colored)",
        "QU0297": "Puruchuco Nivel I (UR073, par roto de UR063)",
        "QU0288": "Puruchuco Nivel II (UR064)",
        "QU0292": "Puruchuco Nivel II (UR068, 3 secciones A+B+C suman UR067/UR066)",
        "QU0290": "Puruchuco Nivel III (UR066, par de UR067; KFG registra 1 suma PP)",
        "QU0291": "Puruchuco Nivel III (UR067, par de UR066; KFG registra 0 sumas PP)",
        "QU0067": "Ica real (AS057, formato proporcional 1:2 de Urton 2025)",
        "QU0048": "Suma interna por grupos detectada en try-9 y try-10",
    }
    out = []
    for f in fichas:
        q = f["quipu_id"]
        if q not in CONTROLES:
            continue
        ri = f["record_index"]
        kinfo = ficha_to_kfg.get((q, ri), {})
        r0 = by_key.get((q, ri, "R0"), {})
        r2 = by_key.get((q, ri, "R2"), {})
        r3 = by_key.get((q, ri, "R3"), {})
        out.append({
            "quipu_id": q,
            "record_index": ri,
            "alias": f["alias"],
            "kfg_id": kinfo.get("kfg_id", ""),
            "region": f["region"],
            "n_cuerdas": f["n_cuerdas"],
            "n_grupos": len(f["b"]),
            "kfg_pp": kinfo.get("kfg_pp", 0),
            "kfg_indexed": kinfo.get("kfg_indexed", 0),
            "kfg_colored": kinfo.get("kfg_colored", 0),
            "kfg_top_cords": kinfo.get("kfg_top_cords", 0),
            "kfg_group_group": kinfo.get("kfg_group_group", 0),
            "n_sumas_R0": r0.get("n_sumas", 0),
            "n_sumas_R2": r2.get("n_sumas", 0),
            "n_sumas_R3": r3.get("n_sumas", 0),
            "p_N_orden_mayor_R2": r2.get("p_N_orden_mayor", ""),
            "p_N1g_R2": r2.get("p_N1g", ""),
            "p_N1v_R2": r2.get("p_N1v", ""),
            "nota": notas_ctrl.get(q, ""),
        })
    return out


def correr_potencia(fichas: list[dict], B: int = 199, seed: int = SEED) -> list[dict]:
    """SPEC §4: inserta en 100 fichas reales (semilla) un bloque 'total + sumandos' sintético
    (un total igual a la suma de 3-6 cuerdas contiguas tomadas de la anfitriona) y mide si la
    ficha pasa a p <= 0,05 con N-orden-mayor."""
    rng = np.random.default_rng(seed + 777)
    # Elegir 100 fichas anfitrionas que tengan al menos 6 cuerdas con valor > 0 en R2 y >= 3 grupos
    elegibles = []
    for f in fichas:
        vals = f["vals"]["R2"]
        if len(f["b"]) >= 3 and np.sum(vals > 0) >= 6:
            elegibles.append(f)
    idx_sel = rng.choice(len(elegibles), size=min(100, len(elegibles)), replace=False)
    anfitrionas = [elegibles[i] for i in sorted(idx_sel)]

    out = []
    for k_bloque in (1, 2, 3):
        # k_bloque = número de bloques sintéticos 'total + sumandos' insertados como grupo(s) nuevo(s)
        # k_bloque = 1 es el caso base literal de la SPEC ("un bloque «total + sumandos» sintético");
        # reportamos también k_bloque = 2 y 3 para documentar la curva de dosis-respuesta frente al ruido de fondo.
        pasa_base = 0
        pasa_iny = 0
        delta_sumas_list = []

        for idx_f, f in enumerate(anfitrionas):
            vals_base = f["vals"]["R2"]
            b_base = list(f["b"])
            pos_vals = vals_base[vals_base > 0]

            # p base con N-orden-mayor
            ns_base, _, _ = detectar_conteos_jit(vals_base, 2, 250)
            rng_b = np.random.default_rng(seed + 900000 + k_bloque * 10000 + idx_f * 2)
            ge_b = 0
            for _ in range(B):
                v_p = perm_orden_mayor(vals_base, b_base, rng_b)
                s_p, _, _ = detectar_conteos_jit(v_p, 2, 250)
                if s_p >= ns_base:
                    ge_b += 1
            p_base = (1 + ge_b) / (1 + B)
            if p_base <= 0.05:
                pasa_base += 1

            # Construir k_bloque bloques sintéticos: un total en un grupo y sus 3-6 sumandos en el grupo contiguo
            # (para que N-orden-mayor pueda separarlos o alterarlos al permutar los grupos)
            rng_s = np.random.default_rng(seed + 950000 + k_bloque * 10000 + idx_f * 2 + 1)
            vals_iny = vals_base.copy()
            b_iny = list(b_base)

            for _ in range(k_bloque):
                m_sum = int(rng_s.integers(3, 7))  # 3..6 cuerdas
                # Tomar m_sum cuerdas contiguas con valor > 0 de la anfitriona
                start_p = int(rng_s.integers(0, max(1, len(pos_vals) - m_sum + 1)))
                summands = pos_vals[start_p:start_p + m_sum].copy()
                tot_val = int(np.sum(summands))
                if tot_val < 11:
                    summands = summands * 11
                    tot_val = int(np.sum(summands))

                # Insertamos el total al final del último grupo existente y los sumandos al inicio de un grupo nuevo,
                # de modo que su contigüidad depende del orden relativo entre ambos grupos (sensible a N-orden-mayor).
                s_last, e_last = b_iny[-1]
                vals_iny = np.concatenate([vals_iny, np.array([tot_val], dtype=np.int64), summands])
                b_iny[-1] = (s_last, e_last + 1)
                b_iny.append((e_last + 1, e_last + 1 + len(summands)))

            ns_iny, _, _ = detectar_conteos_jit(vals_iny, 2, 250)
            delta_sumas_list.append(int(ns_iny - ns_base))

            ge_i = 0
            for _ in range(B):
                v_p = perm_orden_mayor(vals_iny, b_iny, rng_s)
                s_p, _, _ = detectar_conteos_jit(v_p, 2, 250)
                if s_p >= ns_iny:
                    ge_i += 1
            p_iny = (1 + ge_i) / (1 + B)
            if p_iny <= 0.05:
                pasa_iny += 1

        n_anf = len(anfitrionas)
        out.append({
            "bloques_insertados": k_bloque,
            "n_anfitrionas": n_anf,
            "tasa_p05_sin_insercion": round(pasa_base / n_anf, 4),
            "tasa_p05_con_insercion": round(pasa_iny / n_anf, 4),
            "delta_sumas_medio": round(float(np.mean(delta_sumas_list)), 2),
        })
    return out


def evaluar_formato_sumas(fichas: list[dict], B: int = 199, seed: int = SEED) -> list[dict]:
    """SPEC §5: Para cada ficha con zonas de 6 unidades (`comun.zonas`), ¿la zona contiene o limita
    con totales detectados (un total cuyo tramo de sumandos coincide con la zona o con 2+ de sus
    unidades)? Cuenta real frente a N-orden-mayor."""
    # Primero comprobar QU1001 depurado
    f_huanuco = comun.cargar_huanuco()
    v_h = np.where(~np.isnan(f_huanuco["v"]), f_huanuco["v"].astype(np.int64), -1)
    sumas_h = detectar_sumas_detalle(v_h, 2, 250)

    def _zona_acopla_suma(partes: list[tuple[int, int]], sumas_det: list[dict]) -> int:
        z_ini = partes[0][0]
        z_fin = partes[-1][1] - 1
        hits = 0
        for s in sumas_det:
            t_idx = s["total_idx"]
            a, b_end = s["start_idx"], s["end_idx"]
            # ¿El total está dentro de la zona o limita con ella (a <= 2 cuerdas de sus bordes)?
            en_o_limita = (z_ini - 2 <= t_idx <= z_fin + 2)
            if not en_o_limita:
                continue
            # ¿Su tramo de sumandos [a, b_end] solapa con >= 2 unidades de la zona?
            u_tocadas = sum(1 for (us, ue) in partes if max(a, us) <= min(b_end, ue - 1))
            if u_tocadas >= 2:
                hits += 1
        return hits

    rows = [{
        "quipu_id": "QU1001",
        "record_index": 1,
        "n_zonas_6u": len(comun.zonas(f_huanuco)),
        "n_sumas_R2": len(sumas_h),
        "zonas_con_suma_acoplada": 0,
        "acoples_reales": 0,
        "acoples_nulo_media": 0.0,
        "p_N_orden_mayor": 1.0,
        "nota": "Referencia QU1001 depurado (G1-G4): totales implícitos, 0 cuerdas-suma explícitas",
    }]

    tot_zonas = 0
    tot_zonas_acopladas = 0
    tot_acoples_real = 0
    tot_acoples_null = np.zeros(B, dtype=np.int64)

    for idx_f, f in enumerate(fichas):
        zs = comun.zonas(f)
        if not zs:
            continue
        vals = f["vals"]["R2"]
        det_real = detectar_sumas_detalle(vals, 2, 250)
        acoples_f = 0
        z_con_hit = 0
        for z in zs:
            h = _zona_acopla_suma(z["partes"], det_real)
            acoples_f += h
            if h > 0:
                z_con_hit += 1

        tot_zonas += len(zs)
        tot_zonas_acopladas += z_con_hit
        tot_acoples_real += acoples_f

        rng = np.random.default_rng(seed + 800000 + idx_f)
        null_f = np.zeros(B, dtype=np.int64)
        for rep in range(B):
            v_p = perm_orden_mayor(vals, f["b"], rng)
            det_p = detectar_sumas_detalle(v_p, 2, 250)
            if det_p:
                null_f[rep] = sum(_zona_acopla_suma(z["partes"], det_p) for z in zs)
        tot_acoples_null += null_f

        p_f = float((1 + np.sum(null_f >= acoples_f)) / (1 + B))
        rows.append({
            "quipu_id": f["quipu_id"],
            "record_index": f["record_index"],
            "n_zonas_6u": len(zs),
            "n_sumas_R2": len(det_real),
            "zonas_con_suma_acoplada": z_con_hit,
            "acoples_reales": acoples_f,
            "acoples_nulo_media": round(float(np.mean(null_f)), 3),
            "p_N_orden_mayor": round(p_f, 5),
            "nota": f["region"],
        })

    p_tot = float((1 + np.sum(tot_acoples_null >= tot_acoples_real)) / (1 + B))
    rows.insert(1, {
        "quipu_id": "TOTAL_CORPUS",
        "record_index": 0,
        "n_zonas_6u": tot_zonas,
        "n_sumas_R2": sum(r["n_sumas_R2"] for r in rows[1:]),
        "zonas_con_suma_acoplada": tot_zonas_acopladas,
        "acoples_reales": tot_acoples_real,
        "acoples_nulo_media": round(float(np.mean(tot_acoples_null)), 2),
        "p_N_orden_mayor": round(p_tot, 5),
        "nota": f"{len(rows)-1} fichas con zonas de 6 unidades",
    })
    return rows


def construir_auditoria(
    fichas: list[dict],
    fichas_rows: list[dict],
    ficha_to_kfg: dict[tuple[str, int], dict],
) -> list[dict]:
    """SPEC §6: Para cada quipu con >= 2 apoyos en docs/consenso_metodos.csv (leído dinámicamente)
    más los 10 primeros de este intento: frac_rotas, familia de duplicados, n_sumas y p (R2 y R3),
    conteos del KFG, tiene_hueco_medido, región y advertencias."""
    consenso_path = REPO / "docs" / "consenso_metodos.csv"
    apoyos_map: dict[str, int] = {}
    consenso_ge2: list[str] = []
    with open(consenso_path, encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            qid = r["quipu_id"].strip()
            ap = int(r["apoyos"]) if r["apoyos"].isdigit() else 0
            apoyos_map[qid] = ap
            if ap >= 2:
                consenso_ge2.append(qid)

    # Top 10 de este intento (ordenados por p_N_orden_mayor en R2 ascendente, y luego por exceso de sumas sobre el nulo)
    r2_rows = [
        r for r in fichas_rows
        if r["regla"] == "R2" and r["n_sumas"] > 0
    ]
    r2_sorted = sorted(
        r2_rows,
        key=lambda r: (
            float(r["p_N_orden_mayor"]),
            -(r["n_sumas"] - float(r["media_N_orden_mayor"])),
            -r["n_sumas"],
        ),
    )
    top10_ids = []
    for r in r2_sorted:
        if r["quipu_id"] not in top10_ids:
            top10_ids.append(r["quipu_id"])
        if len(top10_ids) == 10:
            break

    target_ids = []
    for q in consenso_ge2 + top10_ids:
        if q not in target_ids:
            target_ids.append(q)

    f_by_q = {}
    for f in fichas:
        # Si un quipu tiene varias fichas, quedarse con record_index=1
        if f["quipu_id"] not in f_by_q or f["record_index"] == 1:
            f_by_q[f["quipu_id"]] = f

    rows_by_q_regla = {}
    for r in fichas_rows:
        key = (r["quipu_id"], r["regla"])
        if key not in rows_by_q_regla or r["record_index"] == 1:
            rows_by_q_regla[key] = r

    aud_rows = []
    for q in target_ids:
        f = f_by_q.get(q)
        if f is None:
            continue
        ri = f["record_index"]
        r2 = rows_by_q_regla.get((q, "R2"), {})
        r3 = rows_by_q_regla.get((q, "R3"), {})
        kinfo = ficha_to_kfg.get((q, ri), {})

        adv = []
        if f["n_con_term"] > 0 and f["frac_rotas"] >= 0.30:
            adv.append(
                f"{f['n_rotas_b']}/{f['n_con_term']} cuerdas rotas ({100*f['frac_rotas']:.0f}%): valores posiblemente truncados"
            )
        elif f["n_con_term"] == 0:
            adv.append("sin datos de terminación en okr_cord (as1_as9)")

        if q == "QU0118":
            adv.append("duplicado de QU0458 (mismo quipu en Berlín leído al revés; KFG: KH0473 duplicate of KH0121)")
        elif q == "QU0458":
            adv.append("duplicado invertido de QU0118 (excluido en tests globales)")
        elif q == "QU0269":
            adv.append("duplicado físico de QU0434")
        elif q == "QU0434":
            adv.append("duplicado físico de QU0269 (excluido en tests globales)")

        if not f["tiene_hueco_medido"]:
            adv.append("sin hueco medido en okr_cord_cluster")

        ns_r2 = r2.get("n_sumas", 0)
        ns_r3 = r3.get("n_sumas", 0)
        if ns_r2 > 0 and ns_r3 < ns_r2 * 0.5:
            adv.append(f"pierde {ns_r2 - ns_r3}/{ns_r2} sumas al excluir cuerdas rotas (R3)")

        origen = []
        if q in consenso_ge2:
            origen.append(f"consenso({apoyos_map.get(q, 0)})")
        if q in top10_ids:
            origen.append(f"top10_try12(#{top10_ids.index(q)+1})")

        aud_rows.append({
            "quipu_id": q,
            "origen": "+".join(origen),
            "apoyos_consenso": apoyos_map.get(q, 0),
            "kfg_id": kinfo.get("kfg_id", ""),
            "region": f["region"],
            "n_cuerdas": f["n_cuerdas"],
            "n_rotas_B": f["n_rotas_b"],
            "n_con_terminacion": f["n_con_term"],
            "frac_rotas": round(float(f["frac_rotas"]), 4) if not np.isnan(f["frac_rotas"]) else "",
            "familia_duplicados": f["familia_dup"],
            "tiene_hueco_medido": f["tiene_hueco_medido"],
            "n_sumas_R2": ns_r2,
            "p_N_orden_mayor_R2": r2.get("p_N_orden_mayor", ""),
            "p_N1g_R2": r2.get("p_N1g", ""),
            "p_N1v_R2": r2.get("p_N1v", ""),
            "n_sumas_R3": ns_r3,
            "p_N_orden_mayor_R3": r3.get("p_N_orden_mayor", ""),
            "p_N1g_R3": r3.get("p_N1g", ""),
            "p_N1v_R3": r3.get("p_N1v", ""),
            "kfg_pp": kinfo.get("kfg_pp", 0),
            "kfg_indexed": kinfo.get("kfg_indexed", 0),
            "kfg_colored": kinfo.get("kfg_colored", 0),
            "kfg_top_cords": kinfo.get("kfg_top_cords", 0),
            "kfg_group_group": kinfo.get("kfg_group_group", 0),
            "advertencias": "; ".join(adv),
        })
    return aud_rows


# =============================================================== 7. Figuras PNG (limpias, 150 dpi, sin título)
def generar_figuras(
    val_por_ficha: list[dict],
    dist_plot_data: dict,
    out_dir: Path = OUT,
) -> None:
    """Genera fig_validacion.png, fig_nulos.png y fig_handedness.png."""
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "font.size": 10,
    })

    # 1. fig_validacion.png: nuestro n_sumas (R2) frente al del KFG, escala log1p, con la diagonal
    rows_b = [r for r in val_por_ficha if r["en_kfg_browser"] == 1 and r["kfg_n_sumas_browser"] != ""]
    x_kfg = np.log1p(np.array([float(r["kfg_n_sumas_browser"]) for r in rows_b]))
    y_our = np.log1p(np.array([float(r["n_sumas_R2"]) for r in rows_b]))

    fig, ax = plt.subplots(figsize=(5.6, 4.8), dpi=150)
    mx = max(float(np.max(x_kfg)), float(np.max(y_our))) + 0.2
    ax.plot([0, mx], [0, mx], linestyle="--", color="#666666", linewidth=1.2, label="Identidad (y = x)")
    ax.scatter(x_kfg, y_our, alpha=0.45, s=22, color="#1b5e20", edgecolors="none", label="Fichas cruzadas (R2)")
    ax.set_xlim(-0.1, mx)
    ax.set_ylim(-0.1, mx)
    ax.set_xlabel("KFG # Pendant-Pendant Sums [log(1 + n)]")
    ax.set_ylabel("Nuestro detector R2 [log(1 + n)]")
    ax.grid(True, linestyle=":", alpha=0.4)
    ax.legend(frameon=True, facecolor="white", loc="upper left")
    fig.tight_layout()
    fig.savefig(out_dir / "fig_validacion.png", dpi=150)
    plt.close(fig)

    # 2. fig_nulos.png: suma real del corpus frente a la nula para cada nulo y regla
    reglas = ("R0", "R2", "R3")
    nulos_nombres = ("N_orden_mayor", "N1g", "N1v")
    colores_nulo = {"N_orden_mayor": "#1f77b4", "N1g": "#ff7f0e", "N1v": "#2ca02c"}
    etiquetas_nulo = {
        "N_orden_mayor": "N-orden-mayor (grupos)",
        "N1g": "N1g (dentro de grupo)",
        "N1v": "N1v (toda la ficha)",
    }

    fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.0), dpi=150, sharey=True)
    for idx_r, regla in enumerate(reglas):
        ax = axes[idx_r]
        real_val = None
        for nm in nulos_nombres:
            d = dist_plot_data[(regla, nm)]
            real_val = d["real_total"]
            ax.hist(
                d["rep_totals"],
                bins=18,
                alpha=0.45,
                color=colores_nulo[nm],
                label=etiquetas_nulo[nm],
                edgecolor=colores_nulo[nm],
                linewidth=0.8,
            )
        if real_val is not None:
            ax.axvline(real_val, color="#b71c1c", linestyle="-", linewidth=2.0, label=f"Real ({real_val})")
        ax.set_xlabel(f"Total de sumas en el corpus ({regla})")
        if idx_r == 0:
            ax.set_ylabel("Réplicas del nulo")
        ax.grid(True, linestyle=":", alpha=0.4)
        ax.legend(frameon=True, facecolor="white", fontsize=8.5, loc="upper left")
    fig.tight_layout()
    fig.savefig(out_dir / "fig_nulos.png", dpi=150)
    plt.close(fig)

    # 3. fig_handedness.png: f_der real frente a nula (para R2 con los 3 nulos)
    fig, ax = plt.subplots(figsize=(6.2, 4.2), dpi=150)
    real_f_der = None
    for nm in nulos_nombres:
        d = dist_plot_data[("R2", nm)]
        real_f_der = d["real_f_der"]
        vals_f = d["rep_f_der"][~np.isnan(d["rep_f_der"])]
        ax.hist(
            vals_f,
            bins=18,
            alpha=0.45,
            color=colores_nulo[nm],
            label=f"{etiquetas_nulo[nm]} (media {np.mean(vals_f):.3f})",
            edgecolor=colores_nulo[nm],
            linewidth=0.8,
        )
    if real_f_der is not None:
        ax.axvline(
            real_f_der,
            color="#b71c1c",
            linestyle="-",
            linewidth=2.0,
            label=f"Real R2 ({real_f_der:.3f})",
        )
    ax.axvline(0.5, color="#555555", linestyle="--", linewidth=1.1, label="Simetría 50/50 (0.500)")
    ax.set_xlabel("Fracción de sumas hacia la derecha (f_der, total a la izquierda de sumandos)")
    ax.set_ylabel("Réplicas del nulo (R2)")
    ax.grid(True, linestyle=":", alpha=0.4)
    ax.legend(frameon=True, facecolor="white", fontsize=8.5, loc="best")
    fig.tight_layout()
    fig.savefig(out_dir / "fig_handedness.png", dpi=150)
    plt.close(fig)


def guardar_csv(fpath: Path, rows: list[dict]) -> None:
    if not rows:
        return
    fpath.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys())
    with open(fpath, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


# =============================================================== 8. Main
def main() -> None:
    parser = argparse.ArgumentParser(description="try-12: Sumas de Ascher con el KFG como control externo")
    parser.add_argument("--quick", action="store_true", help="Corrida rápida con B=19 permutaciones")
    args = parser.parse_args()

    t_start = time.time()
    B = 19 if args.quick else 199
    OUT.mkdir(parents=True, exist_ok=True)

    # Compilar función JIT con un vector mínimo
    detectar_conteos_jit(np.array([15, 5, 10, -1, 0], dtype=np.int64), 2, 250)

    # 1. Cruce con KFG
    t0 = time.time()
    cruce_rows, ficha_to_kfg, _ = kfg_mod.cruzar_kfg_corpus()
    pps_rows = kfg_mod.cargar_kfg_pps()
    guardar_csv(OUT / "kfg_cruce.csv", cruce_rows)

    # 2. Cargar fichas con R0, R2, R3
    fichas = cargar_fichas_reglas()
    t_load = time.time() - t0

    # 3. Guardar todas las sumas detectadas con R2 (out/sumas.csv)
    t0 = time.time()
    sumas_r2_rows = []
    for f in fichas:
        det = detectar_sumas_detalle(f["vals"]["R2"], 2, 250)
        for s in det:
            t_idx = s["total_idx"]
            a, b_end = s["start_idx"], s["end_idx"]
            sumas_r2_rows.append({
                "quipu_id": f["quipu_id"],
                "record_index": f["record_index"],
                "total_recorded_order": f["orden"][t_idx],
                "total_idx0": t_idx,
                "total_value": s["total_val"],
                "num_pos_summands": s["num_pos_summands"],
                "num_span_cords": s["num_span_cords"],
                "handedness_dir": s["handedness_dir"],
                "handedness": s["handedness"],
                "summand_start_order": f["orden"][a],
                "summand_end_order": f["orden"][b_end],
                "pos_summand_values": "+".join(str(x) for x in s["pos_values"]),
            })
    guardar_csv(OUT / "sumas.csv", sumas_r2_rows)

    # 4. Validación externa
    val_por_ficha, val_resumen = ejecutar_validacion_externa(fichas, ficha_to_kfg, pps_rows)
    guardar_csv(OUT / "validacion_externa.csv", val_por_ficha)
    guardar_csv(OUT / "validacion_resumen.csv", val_resumen)
    t_val = time.time() - t0

    # 5. Nulos dentro de la ficha y tests globales
    t0 = time.time()
    fichas_rows, global_rows, dist_plot_data = correr_nulos_y_global(fichas, B=B, seed=SEED)
    guardar_csv(OUT / "fichas.csv", fichas_rows)
    guardar_csv(OUT / "global.csv", global_rows)
    t_nulos = time.time() - t0

    # 6. Controles, Potencia, Formato y Auditoría
    t0 = time.time()
    ctrl_rows = tabla_controles(fichas, fichas_rows, ficha_to_kfg)
    guardar_csv(OUT / "controles.csv", ctrl_rows)

    pot_rows = correr_potencia(fichas, B=B, seed=SEED)
    guardar_csv(OUT / "potencia.csv", pot_rows)

    fmt_rows = evaluar_formato_sumas(fichas, B=B, seed=SEED)
    guardar_csv(OUT / "formato_sumas.csv", fmt_rows)

    aud_rows = construir_auditoria(fichas, fichas_rows, ficha_to_kfg)
    guardar_csv(OUT / "auditoria.csv", aud_rows)

    generar_figuras(val_por_ficha, dist_plot_data, OUT)
    t_post = time.time() - t0
    t_total = time.time() - t_start

    # =========================================================== Resumen en consola
    n_sr = len(cruce_rows)
    n_sr_browser = sum(r["en_kfg_browser"] for r in cruce_rows)
    n_l1 = len(fichas)
    n_l1_browser = sum(1 for f in fichas if ficha_to_kfg.get((f["quipu_id"], f["record_index"]), {}).get("en_kfg_browser") == 1)
    n_l1_pps = sum(1 for f in fichas if ficha_to_kfg.get((f["quipu_id"], f["record_index"]), {}).get("en_kfg_db_pps") == 1)

    print(f"=== try-12 · Sumas de Ascher con el KFG como control externo ({'QUICK B=19' if args.quick else 'FULL B=199'}) ===")
    print(f"Tiempos: total={t_total:.2f}s (carga={t_load:.2f}s, validacion={t_val:.2f}s, nulos={t_nulos:.2f}s, post+figs={t_post:.2f}s)")
    print(
        f"Cruce KFG: {n_sr_browser}/{n_sr} registros en source_record cruzan con el Browser (711 khipus); "
        f"de las {n_l1} fichas con cuerdas de nivel 1, {n_l1_browser}/{n_l1} están en el Browser y {n_l1_pps} tienen sumas en db_pps.html (5.583/6.956 sumas PP)."
    )
    print("\n--- Validación externa (KFG vs nuestro detector) ---")
    for r in val_resumen:
        print(
            f"  {r['regla']}: Spearman r={r['spearman_r']:.4f} (p={r['spearman_p']:.2e}), "
            f"conteos exactos={r['fichas_conteo_exacto']}/{r['n_fichas_cruzadas_browser']}, "
            f"nuestras={r['nuestras_sumas_min2']} (min3={r['nuestras_sumas_min3']}), "
            f"recuperadas={r['recuperadas_total']}/{r['kfg_sumas_en_corpus']} "
            f"(gp={r['recuperadas_mapeo_gp']}, fallback={r['recuperadas_fallback_valores']}, fallos_mapeo={r['fallos_mapeo_gp']}), "
            f"recall={r['recall_global']:.4f} (sobre mapeadas={r['recall_sobre_mapeadas']:.4f}), prec={r['precision_global']:.4f}"
        )

    print("\n--- Test global por nulo (sin duplicados: 585 fichas) ---")
    for r in global_rows:
        if r["region"] == "TODAS":
            print(
                f"  {r['regla']} | {r['nulo']:13s}: real={r['sumas_reales']:4d} vs nulo={r['sumas_nulo_media']:7.1f}±{r['sumas_nulo_sd']:5.1f} "
                f"(destruye={r['sumas_destruidas']:+6.1f}, {r['pct_destruido']:+5.1f}%), z={r['z_global']:+6.2f}, p={r['p_global']:.4f}, "
                f"p<=0.05: {r['fichas_p05_obs']}/{r['n_fichas_sin_dup']} (esp {r['fichas_p05_esp']}), q<=0.10: {r['fichas_q10_obs']} | "
                f"f_der real={r['f_der_real']} vs nula={r['f_der_nulo_media']}±{r['f_der_nulo_sd']} (p={r['p_f_der']})"
            )

    print("\n--- Controles ---")
    for r in ctrl_rows:
        print(
            f"  {r['quipu_id']} ({r['kfg_id']}): KFG(PP={r['kfg_pp']}, idx={r['kfg_indexed']}, col={r['kfg_colored']}, top={r['kfg_top_cords']}) | "
            f"Nuestro R0={r['n_sumas_R0']}, R2={r['n_sumas_R2']}, R3={r['n_sumas_R3']} | "
            f"p_R2(OM={r['p_N_orden_mayor_R2']}, N1g={r['p_N1g_R2']}, N1v={r['p_N1v_R2']})"
        )

    print("\n--- Potencia (100 anfitrionas, N-orden-mayor, R2) ---")
    for r in pot_rows:
        print(
            f"  bloques={r['bloques_insertados']}: p<=0.05 base={100*r['tasa_p05_sin_insercion']:.1f}% -> "
            f"con inserción={100*r['tasa_p05_con_insercion']:.1f}% (delta sumas medio={r['delta_sumas_medio']:+.2f})"
        )

    print("\n--- Formato 6 unidades y sumas ---")
    for r in fmt_rows[:2]:
        print(
            f"  {r['quipu_id']}: zonas={r['n_zonas_6u']}, zonas_acopladas={r['zonas_con_suma_acoplada']}, "
            f"acoples_reales={r['acoples_reales']} vs nulo={r['acoples_nulo_media']} (p={r['p_N_orden_mayor']})"
        )

    print(f"\n--- Auditoría de candidatos ({len(aud_rows)} quipus) ---")
    for r in aud_rows[:12]:
        print(
            f"  {r['quipu_id']} [{r['origen']}]: rotas={r['frac_rotas']}, R2={r['n_sumas_R2']} (p_OM={r['p_N_orden_mayor_R2']}), "
            f"R3={r['n_sumas_R3']} (p_OM={r['p_N_orden_mayor_R3']}), KFG_PP={r['kfg_pp']} | adv: {r['advertencias']}"
        )


if __name__ == "__main__":
    main()
